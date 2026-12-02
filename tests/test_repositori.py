import os
import sqlite3
import tempfile
import unittest

from contextlib import closing
from functools import partial

from app.database.connection import get_connection, init_db
from app.models.fasilitas import Fasilitas
from app.models.kategori import ambil_kategori
from app.models.pengaduan import Pengaduan, StatusPengaduan
from app.models.pengguna import Admin, Pelapor, Teknisi
from app.models.tugas import TugasPemeliharaan

from app.repositories.repositori_fasilitas import FasilitasRepositori
from app.repositories.repositori_notifikasi import NotifikasiRepositori
from app.repositories.repositori_pengaduan import PengaduanRepositori
from app.repositories.repositori_pengguna import PenggunaRepositori


class TestRepositori(unittest.TestCase):

    def setUp(self):

        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)

        init_db(self.path)

        buat = partial(get_connection, self.path)

        self.buat = buat

        self.pengguna = PenggunaRepositori(buat)
        self.fasilitas = FasilitasRepositori(buat)

        self.pengaduan = PengaduanRepositori(
            buat,
            self.pengguna,
            self.fasilitas
        )

        self.notifikasi = NotifikasiRepositori(
            buat,
            self.pengguna
        )

        self.pelapor = self.pengguna.simpan(
            Pelapor("Sari", "sari@mail.com", "x")
        )

        self.admin = self.pengguna.simpan(
            Admin("Adm", "adm@mail.com", "x")
        )

        self.teknisi = self.pengguna.simpan(
            Teknisi("Tono", "tono@mail.com", "x")
        )

        self.fas = self.fasilitas.simpan(
            Fasilitas("AC 101", "Gedung A", "Rusak")
        )

    def tearDown(self):

        if os.path.exists(self.path):
            os.remove(self.path)

    # TEST 01

    def test_01_simpan_baca_pengguna(self):

        dibaca = self.pengguna.ambil_berdasarkan_id(
            self.pelapor.id_pengguna
        )

        self.assertEqual(dibaca.peran, "Pelapor")
        self.assertTrue(dibaca.cek_password("x"))

        self.assertIsInstance(
            self.pengguna.ambil_berdasarkan_id(
                self.teknisi.id_pengguna
            ),
            Teknisi
        )

    # TEST 02

    def test_02_simpan_baca_fasilitas(self):

        dibaca = self.fasilitas.ambil_berdasarkan_id(
            self.fas.id_fasilitas
        )

        self.assertEqual(
            (dibaca.nama, dibaca.aktif),
            ("AC 101", True)
        )

    # TEST 03

    def test_03_pengaduan_lengkap_dengan_riwayat(self):

        p = Pengaduan.ajukan(
            self.pelapor,
            self.fas,
            ambil_kategori("Jaringan"),
            "WiFi mati"
        )

        self.pengaduan.simpan(p)

        p.ubah_status(
            StatusPengaduan.DIVERIFIKASI,
            self.admin
        )

        self.pengaduan.simpan(p)

        dibaca = self.pengaduan.ambil_berdasarkan_id(
            p.id_pengaduan
        )

        self.assertEqual(
            dibaca.status,
            StatusPengaduan.DIVERIFIKASI
        )

        self.assertEqual(len(dibaca.riwayat), 2)
        self.assertEqual(dibaca.kategori.nama, "Jaringan")
        self.assertEqual(dibaca.pelapor.email, "sari@mail.com")

    # TEST 04

    def test_04_email_ganda_galat(self):

        with self.assertRaises(sqlite3.IntegrityError):

            self.pengguna.simpan(
                Pelapor("Lain", "sari@mail.com", "y")
            )

    # TEST 05

    def test_05_cari_email_tidak_ada(self):

        self.assertIsNone(
            self.pengguna.cari_berdasarkan_email(
                "tidak@ada.com"
            )
        )

        self.assertIsNotNone(
            self.pengguna.cari_berdasarkan_email(
                "SARI@mail.com"
            )
        )

    # TEST 06

    def test_06_dua_tugas_satu_pengaduan_melanggar_unique(self):

        p = Pengaduan.ajukan(
            self.pelapor,
            self.fas,
            ambil_kategori("Listrik"),
            "Mati lampu"
        )

        self.pengaduan.simpan(p)

        p.pasang_tugas(
            TugasPemeliharaan(p, self.teknisi)
        )

        self.pengaduan.simpan(p)

        with self.assertRaises(sqlite3.IntegrityError):

            with closing(self.buat()) as k, k:

                k.execute(
                    """
                    INSERT INTO maintenance_tasks
                    (complaint_id, teknisi_id, tanggal_penugasan)
                    VALUES (?, ?, ?)
                    """,
                    (
                        p.id_pengaduan,
                        self.teknisi.id_pengguna,
                        "2026-11-29T10:00:00"
                    )
                )

    # TEST 07

    def test_07_pengaduan_fasilitas_nonaktif_tetap_dimuat(self):

        p = Pengaduan.ajukan(
            self.pelapor,
            self.fas,
            ambil_kategori("Furnitur"),
            "Kursi patah"
        )

        self.pengaduan.simpan(p)

        self.fas.nonaktifkan()

        self.fasilitas.simpan(self.fas)

        dibaca = self.pengaduan.ambil_berdasarkan_id(
            p.id_pengaduan
        )

        self.assertFalse(dibaca.fasilitas.aktif)

    # TEST 08

    def test_08_tugas_dan_catatan_progres_tersimpan(self):

        p = Pengaduan.ajukan(
            self.pelapor,
            self.fas,
            ambil_kategori("Listrik"),
            "Korslet"
        )

        self.pengaduan.simpan(p)

        t = TugasPemeliharaan(
            p,
            self.teknisi
        )

        p.pasang_tugas(t)

        t.mulai()

        t.tambah_catatan("cek kabel")

        self.pengaduan.simpan(p)

        t.tambah_catatan("ganti MCB")

        self.pengaduan.simpan(p)

        dibaca = self.pengaduan.ambil_berdasarkan_id(
            p.id_pengaduan
        )

        self.assertEqual(
            [
                c[1]
                for c in dibaca.tugas.catatan_progres
            ],
            ["cek kabel", "ganti MCB"]
        )

        self.assertEqual(
            len(dibaca.riwayat),
            1
        )

    # TEST 09

    def test_09_notifikasi_simpan_dan_tandai(self):

        from app.models.notifikasi import Notifikasi

        n = self.notifikasi.simpan(
            Notifikasi(self.pelapor, "Halo")
        )

        n.tandai_dibaca(self.pelapor)

        self.notifikasi.simpan(n)

        self.assertTrue(
            self.notifikasi.ambil_berdasarkan_id(
                n.id_notifikasi
            ).sudah_dibaca
        )


if __name__ == "__main__":
    unittest.main()