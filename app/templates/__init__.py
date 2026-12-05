"""Aplikasi Flask. create_app() adalah titik komposisi (DIP):
objek konkret dibuat di sini lalu disuntikkan ke layanan lewat konstruktor.
"""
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
    from app.services.layanan_pengaduan import LayananPengaduan

    app = Flask(__name__)
    app.config.from_object(Config)
    if konfigurasi:
        app.config.update(konfigurasi)

    path = app.config["DATABASE"]
    init_db(path)                                                    # (a)
    buat_koneksi = partial(get_connection, path)
    r_pengguna = PenggunaRepositori(buat_koneksi)                    # (b)
    r_fasilitas = FasilitasRepositori(buat_koneksi)
    r_pengaduan = PengaduanRepositori(buat_koneksi, r_pengguna, r_fasilitas)
    r_notifikasi = NotifikasiRepositori(buat_koneksi, r_pengguna)

    app.extensions["pengguna_repositori"] = r_pengguna
    app.extensions["layanan_akun"] = LayananAkun(r_pengguna)         # (c)
    app.extensions["layanan_fasilitas"] = LayananFasilitas(r_fasilitas)
    app.extensions["layanan_pengaduan"] = LayananPengaduan(
        r_pengaduan, r_fasilitas, r_pengguna, r_notifikasi)

    if not r_pengguna.ambil_semua():                                 # (d) seed demo
        r_pengguna.simpan(Admin("Admin Demo", "admin@kampus.test", "admin123"))
        r_pengguna.simpan(Teknisi("Teknisi Demo", "teknisi@kampus.test", "teknisi123"))
        for nama, lokasi, kondisi in [("AC Ruang 101", "Gedung A Lt. 1", "Rusak"),
                                      ("Proyektor Lab 2", "Gedung B Lt. 2", "Kurang baik"),
                                      ("Toilet Lantai 1", "Gedung A Lt. 1", "Baik")]:
            r_fasilitas.simpan(Fasilitas(nama, lokasi, kondisi))

    from app.routes import auth_routes, pelapor_routes, admin_routes, teknisi_routes
    for modul in (auth_routes, pelapor_routes, admin_routes, teknisi_routes):  # (e)
        app.register_blueprint(modul.bp)

    from app.routes.auth_routes import pengguna_saat_ini

    URL_MENU = {"Ajukan Pengaduan": "pelapor.ajukan", "Pengaduan Saya": "pelapor.daftar",
                "Notifikasi": "pelapor.notifikasi", "Daftar Pengaduan": "admin.daftar",
                "Tugas Saya": "teknisi.tugas"}

    @app.context_processor
    def sisipkan():                                                  # (f)
        pengguna = pengguna_saat_ini()
        menu = [(m, URL_MENU.get(m)) for m in pengguna.daftar_menu()] if pengguna else []
        return {"pengguna": pengguna, "menu": menu}

    return app
