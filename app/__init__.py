"""Aplikasi Flask. create_app() adalah titik komposisi (DIP):
objek konkret dibuat di sini lalu disuntikkan ke layanan lewat konstruktor.
"""

import os
from datetime import timedelta
from functools import partial

from flask import Flask

from config import Config


def create_app(konfigurasi=None):
    from app.database.connection import get_connection, init_db
    from app.models.fasilitas import Fasilitas
    from app.models.pengguna import Admin, Teknisi
    from app.repositories.repositori_fasilitas import FasilitasRepositori
    from app.repositories.repositori_notifikasi import NotifikasiRepositori
    from app.repositories.repositori_pengaduan import PengaduanRepositori
    from app.repositories.repositori_pengguna import PenggunaRepositori
    from app.services.layanan_akun import LayananAkun
    from app.services.layanan_fasilitas import LayananFasilitas
    from app.services.kanal_notifikasi import NotifikasiLog, NotifikasiWeb
    from app.services.layanan_laporan import LayananLaporan
    from app.services.layanan_pengaduan import LayananPengaduan

    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.setdefault("PERMANENT_SESSION_LIFETIME", timedelta(days=30))
    if konfigurasi:
        app.config.update(konfigurasi)

    path = app.config["DATABASE"]
    init_db(path)  # (a)
    buat_koneksi = partial(get_connection, path)
    r_pengguna = PenggunaRepositori(buat_koneksi)  # (b)
    r_fasilitas = FasilitasRepositori(buat_koneksi)
    r_pengaduan = PengaduanRepositori(buat_koneksi, r_pengguna, r_fasilitas)
    r_notifikasi = NotifikasiRepositori(buat_koneksi, r_pengguna)

    app.extensions["pengguna_repositori"] = r_pengguna
    app.extensions["layanan_akun"] = LayananAkun(r_pengguna)  # (c)
    app.extensions["layanan_fasilitas"] = LayananFasilitas(r_fasilitas)
    path_log = app.config.get("NOTIFIKASI_LOG") or os.path.join(
        os.path.dirname(os.path.abspath(path)), "notifikasi.log"
    )
    kanal = [
        NotifikasiWeb(r_notifikasi),
        NotifikasiLog(path_log),
    ]  # (c2) kanal notifikasi
    app.extensions["layanan_pengaduan"] = LayananPengaduan(
        r_pengaduan, r_fasilitas, r_pengguna, r_notifikasi, kanal
    )
    app.extensions["layanan_laporan"] = LayananLaporan(r_pengaduan, r_fasilitas)

    if not r_pengguna.ambil_semua():  # (d) seed demo
        r_pengguna.simpan(Admin("Admin Demo", "admin@kampus.test", "admin123"))
        r_pengguna.simpan(Teknisi("Teknisi Demo", "teknisi@kampus.test", "teknisi123"))
        for nama, lokasi, kondisi in [
            ("AC Ruang 101", "Gedung A Lt. 1", "Rusak"),
            ("Proyektor Lab 2", "Gedung B Lt. 2", "Kurang baik"),
            ("Toilet Lantai 1", "Gedung A Lt. 1", "Baik"),
        ]:
            r_fasilitas.simpan(Fasilitas(nama, lokasi, kondisi))

    from app.routes import (
        admin_routes,
        auth_routes,
        pelapor_routes,
        teknisi_routes,
        umum_routes,
    )

    for modul in (
        auth_routes,
        pelapor_routes,
        admin_routes,
        teknisi_routes,
        umum_routes,
    ):  # (e)
        app.register_blueprint(modul.bp)

    from app.routes.slide import daftar_slide
    from app.routes.auth_routes import pengguna_saat_ini

    # Nama menu (dari daftar_menu() tiap peran) -> (endpoint, ikon)
    URL_MENU = {
        "Beranda": ("pelapor.beranda", "beranda"),
        "Ajukan Pengaduan": ("pelapor.ajukan", "tambah"),
        "Pengaduan Saya": ("pelapor.daftar", "daftar"),
        "Notifikasi": ("pelapor.notifikasi", "lonceng"),
        "Data Fasilitas": ("admin.fasilitas", "gedung"),
        "Akun Teknisi": ("admin.teknisi", "pengguna"),
        "Daftar Pengaduan": ("admin.daftar", "daftar"),
        "Riwayat Pemeliharaan": ("admin.riwayat", "riwayat"),
        "Tugas Saya": ("teknisi.tugas", "alat"),
    }
    RUTE_DETAIL = {
        "Pelapor": "pelapor.detail",
        "Admin": "admin.detail",
        "Teknisi": "teknisi.detail",
    }
    JUDUL_RIWAYAT = {
        "Pelapor": "Riwayat Laporan Saya",
        "Admin": "Pengaduan Terbaru",
        "Teknisi": "Tugas Terbaru",
    }

    @app.context_processor
    def sisipkan():  # (f) data bersama untuk topbar dan sidebar
        slide = daftar_slide(app.static_folder)  # foto banner carousel
        pengguna = pengguna_saat_ini()
        if pengguna is None:
            return {"pengguna": None, "menu": [], "slide": slide}
        laporan = app.extensions["layanan_laporan"]
        menu = [(m, *URL_MENU[m]) for m in pengguna.daftar_menu() if m in URL_MENU]
        kata = pengguna.nama.split()
        belum_dibaca = 0
        if pengguna.peran == "Pelapor":
            belum_dibaca = sum(
                not n.sudah_dibaca
                for n in app.extensions["layanan_pengaduan"].daftar_notifikasi(pengguna)
            )
        return {
            "pengguna": pengguna,
            "menu": menu,
            "inisial": "".join(k[0] for k in kata[:2]).upper(),
            "nama_pendek": kata[0] + (f" {kata[1][0]}." if len(kata) > 1 else ""),
            "statistik": laporan.statistik(pengguna),
            "terbaru": laporan.terbaru(pengguna),
            "rute_detail": RUTE_DETAIL[pengguna.peran],
            "judul_riwayat": JUDUL_RIWAYAT[pengguna.peran],
            "belum_dibaca": belum_dibaca,
            "slide": slide,
        }

    return app
