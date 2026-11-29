"""Unit test lapisan model (Asti). Jalankan: python -m unittest tests.test_model -v"""

import pathlib
import unittest

from app.models.fasilitas import Fasilitas
from app.models.kategori import (
    DAFTAR_KATEGORI,
    KategoriPengaduan,
    Prioritas,
    ambil_kategori,
)
from app.models.notifikasi import Notifikasi
from app.models.pengaduan import Pengaduan, StatusPengaduan
from app.models.pengguna import Admin, Pelapor, Pengguna, Teknisi
from app.models.tugas import TugasPemeliharaan

S = StatusPengaduan


def buat_pelapor(id_=1):
    return Pelapor("Budi", "budi@mail.com", "rahasia123", id_pengguna=id_)


def buat_admin():
    return Admin("Admin", "admin@mail.com", "admin123", id_pengguna=2)


def buat_teknisi():
    return Teknisi("Tono", "tono@mail.com", "teknisi123", id_pengguna=3)


def buat_fasilitas():
    return Fasilitas("AC Ruang 101", "Gedung A", "Rusak")


def buat_pengaduan(kategori="Listrik"):
    return Pengaduan.ajukan(
        buat_pelapor(), buat_fasilitas(), ambil_kategori(kategori), "AC tidak dingin"
    )


class TestPengguna(unittest.TestCase):
    def test_hash_bukan_teks_biasa(self):  # NF04
        p = buat_pelapor()
        self.assertNotIn("rahasia123", p.password_hash)
        self.assertIn("$", p.password_hash)
        self.assertTrue(p.cek_password("rahasia123"))
        self.assertFalse(p.cek_password("salah"))

    def test_salt_acak_hash_berbeda(self):
        a = Pelapor("A", "a@mail.com", "sama123")
        b = Pelapor("B", "b@mail.com", "sama123")
        self.assertNotEqual(a.password_hash, b.password_hash)

    def test_email_tidak_valid_ditolak(self):
        for email in ["", "budi", "budi@", "budi@mail", "bu di@mail.com"]:
            with self.assertRaises(ValueError, msg=email):
                Pelapor("Budi", email, "rahasia123")

    def test_nama_atau_password_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            Pelapor("  ", "budi@mail.com", "rahasia123")
        with self.assertRaises(ValueError):
            Pelapor("Budi", "budi@mail.com", "")
        with self.assertRaises(ValueError):
            Pelapor("Budi", "budi@mail.com")  # tanpa password maupun hash

    def test_nonaktifkan_dan_aktifkan_akun(self):
        p = buat_teknisi()
        self.assertTrue(p.aktif)
        p.nonaktifkan()
        self.assertFalse(p.aktif)
        p.aktifkan()
        self.assertTrue(p.aktif)

    def test_muat_dari_password_hash_database(self):
        asli = buat_pelapor()
        muat = Pelapor(
            "Budi",
            "budi@mail.com",
            password_hash=asli.password_hash,
            id_pengguna=1,
            aktif=False,
        )
        self.assertTrue(muat.cek_password("rahasia123"))
        self.assertFalse(muat.aktif)

    def test_polimorfisme_peran_dan_menu(self):  # template T03
        harapan = {
            Pelapor: ("Pelapor", ["Ajukan Pengaduan", "Pengaduan Saya", "Notifikasi"]),
            Admin: (
                "Admin",
                [
                    "Data Fasilitas",
                    "Akun Teknisi",
                    "Daftar Pengaduan",
                    "Riwayat Pemeliharaan",
                ],
            ),
            Teknisi: ("Teknisi", ["Tugas Saya"]),
        }
        for kelas, (peran, menu) in harapan.items():
            pengguna = kelas("Nama", "x@mail.com", "pass123")
            self.assertIsInstance(pengguna, Pengguna)  # LSP
            self.assertEqual(pengguna.peran, peran)
            self.assertEqual(pengguna.daftar_menu(), menu)

    def test_pengguna_abstrak_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            Pengguna("A", "a@mail.com", "pass123")


class TestFasilitas(unittest.TestCase):
    def test_data_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            Fasilitas("", "Gedung A", "Baik")
        with self.assertRaises(ValueError):
            Fasilitas("AC", " ", "Baik")
        with self.assertRaises(ValueError):
            Fasilitas("AC", "Gedung A", None)

    def test_ubah_data_dan_nonaktifkan(self):
        f = buat_fasilitas()
        f.ubah_data("Proyektor", "Gedung B", "Baik")
        self.assertEqual(
            (f.nama, f.lokasi, f.kondisi), ("Proyektor", "Gedung B", "Baik")
        )
        with self.assertRaises(ValueError):
            f.ubah_data("Baru", "", "Baik")
        self.assertEqual(f.nama, "Proyektor")  # tidak berubah setengah
        f.nonaktifkan()
        self.assertFalse(f.aktif)


class TestKategori(unittest.TestCase):
    def test_empat_kategori_sesuai_tabel_6_6(self):
        nilai = {k.nama: (k.prioritas, k.target_hari) for k in DAFTAR_KATEGORI}
        self.assertEqual(
            nilai,
            {
                "Listrik": (Prioritas.TINGGI, 2),
                "Sanitasi": (Prioritas.TINGGI, 2),
                "Jaringan": (Prioritas.SEDANG, 3),
                "Furnitur": (Prioritas.RENDAH, 7),
            },
        )

    def test_kategori_tidak_terdaftar_ditolak(self):
        with self.assertRaises(ValueError):
            ambil_kategori("Atap Bocor")

    def test_prioritas_mengikuti_kategori(self):
        for nama, prio, hari in [
            ("Listrik", Prioritas.TINGGI, 2),
            ("Jaringan", Prioritas.SEDANG, 3),
            ("Furnitur", Prioritas.RENDAH, 7),
        ]:
            p = buat_pengaduan(nama)
            self.assertEqual((p.prioritas, p.target_hari), (prio, hari))

    def test_ocp_kategori_baru_tanpa_ubah_kode(self):
        baru = KategoriPengaduan("Kebersihan", Prioritas.SEDANG, 4)
        DAFTAR_KATEGORI.append(baru)
        try:
            p = Pengaduan.ajukan(
                buat_pelapor(), buat_fasilitas(), ambil_kategori("Kebersihan"), "Kotor"
            )
            self.assertEqual((p.prioritas, p.target_hari), (Prioritas.SEDANG, 4))
        finally:
            DAFTAR_KATEGORI.remove(baru)


class TestStatusDanPengaduan(unittest.TestCase):
    def test_tabel_perpindahan_status(self):  # Tabel 7.5b
        boleh = {
            (S.DIAJUKAN, S.DIVERIFIKASI),
            (S.DIAJUKAN, S.DITOLAK),
            (S.DIVERIFIKASI, S.DITUGASKAN),
            (S.DITUGASKAN, S.DALAM_PERBAIKAN),
            (S.DALAM_PERBAIKAN, S.SELESAI),
        }
        for a in S:
            for b in S:
                self.assertEqual(a.dapat_menjadi(b), (a, b) in boleh, f"{a}->{b}")

    def test_ajukan_membuat_riwayat_pertama(self):
        p = buat_pengaduan()
        self.assertEqual(p.status, S.DIAJUKAN)
        self.assertEqual(len(p.riwayat), 1)
        self.assertIsNone(p.riwayat[0].status_lama)
        self.assertEqual(p.riwayat[0].status_baru, S.DIAJUKAN)

    def test_loncat_status_ditolak_sk13(self):
        p = buat_pengaduan()
        with self.assertRaises(ValueError):
            p.ubah_status(S.SELESAI, buat_admin())
        self.assertEqual(p.status, S.DIAJUKAN)
        self.assertEqual(len(p.riwayat), 1)

    def test_tolak_wajib_alasan(self):
        p = buat_pengaduan()
        with self.assertRaises(ValueError):
            p.ubah_status(S.DITOLAK, buat_admin(), "  ")
        self.assertEqual(p.status, S.DIAJUKAN)
        p.ubah_status(S.DITOLAK, buat_admin(), "Laporan ganda")
        self.assertEqual(p.status, S.DITOLAK)
        self.assertEqual(p.alasan_penolakan, "Laporan ganda")
        with self.assertRaises(ValueError):  # status akhir
            p.ubah_status(S.DIVERIFIKASI, buat_admin())

    def test_ajukan_fasilitas_nonaktif_ditolak_sk06(self):
        f = buat_fasilitas()
        f.nonaktifkan()
        with self.assertRaises(ValueError):
            Pengaduan.ajukan(buat_pelapor(), f, ambil_kategori("Listrik"), "Rusak")

    def test_deskripsi_kosong_ditolak_sk06(self):
        with self.assertRaises(ValueError):
            Pengaduan.ajukan(
                buat_pelapor(), buat_fasilitas(), ambil_kategori("Listrik"), "   "
            )

    def test_pengaduan_lama_tetap_dimuat_walau_fasilitas_nonaktif(self):  # BR14
        f = buat_fasilitas()
        f.nonaktifkan()
        p = Pengaduan(
            buat_pelapor(),
            f,
            ambil_kategori("Listrik"),
            "Rusak",
            id_pengaduan=9,
            status=S.SELESAI,
        )
        self.assertEqual(p.status, S.SELESAI)

    def test_riwayat_bertambah_tiap_ubah_status(self):
        p, admin = buat_pengaduan(), buat_admin()
        p.ubah_status(S.DIVERIFIKASI, admin)
        self.assertEqual(len(p.riwayat), 2)
        self.assertEqual(p.riwayat[-1].status_lama, S.DIAJUKAN)
        self.assertEqual(p.riwayat[-1].status_baru, S.DIVERIFIKASI)
        self.assertIs(p.riwayat[-1].diubah_oleh, admin)

    def test_riwayat_asli_tidak_bisa_diubah_dari_luar(self):
        p = buat_pengaduan()
        p.riwayat.clear()
        self.assertEqual(len(p.riwayat), 1)

    def test_pasang_tugas_hanya_satu(self):
        p = buat_pengaduan()
        p.pasang_tugas(TugasPemeliharaan(p, buat_teknisi()))
        with self.assertRaises(ValueError):
            p.pasang_tugas(TugasPemeliharaan(p, buat_teknisi()))


class TestTugas(unittest.TestCase):
    def setUp(self):
        self.p = buat_pengaduan()
        self.t = TugasPemeliharaan(self.p, buat_teknisi())

    def test_hanya_untuk_teknisi(self):
        with self.assertRaises(ValueError):
            TugasPemeliharaan(self.p, buat_pelapor())

    def test_catatan_sebelum_mulai_ditolak(self):
        with self.assertRaises(ValueError):
            self.t.tambah_catatan("Cek kabel")

    def test_selesai_tanpa_catatan_ditolak_sk17(self):  # BR13
        self.t.mulai()
        for kosong in ["", "   ", None]:
            with self.assertRaises(ValueError):
                self.t.selesai(kosong)
        self.assertFalse(self.t.sudah_selesai)

    def test_alur_normal_tugas(self):
        self.t.mulai()
        self.t.tambah_catatan("Ganti freon")
        self.t.catatan_progres.append("tidak boleh masuk")  # salinan
        self.assertEqual(self.t.catatan_progres, ["Ganti freon"])
        self.t.selesai("AC sudah normal")
        self.assertEqual(self.t.catatan_penyelesaian, "AC sudah normal")
        self.assertIsNotNone(self.t.tanggal_selesai)
        with self.assertRaises(ValueError):
            self.t.tambah_catatan("terlambat")

    def test_tugas_tidak_mengubah_status_pengaduan(self):
        self.t.mulai()
        self.t.selesai("beres")
        self.assertEqual(self.p.status, S.DIAJUKAN)


class TestNotifikasi(unittest.TestCase):
    def test_pesan_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            Notifikasi(buat_pelapor(), " ")

    def test_hanya_penerima_boleh_tandai_dibaca(self):
        penerima = buat_pelapor(id_=1)
        n = Notifikasi(penerima, "Pengaduan berhasil diajukan.")
        with self.assertRaises(PermissionError):
            n.tandai_dibaca(buat_teknisi())
        self.assertFalse(n.sudah_dibaca)
        # objek hasil muat ulang (id sama) tetap dianggap penerima
        n.tandai_dibaca(buat_pelapor(id_=1))
        self.assertTrue(n.sudah_dibaca)


class TestAlurLengkap(unittest.TestCase):
    def test_diajukan_sampai_selesai(self):
        p, admin, teknisi = buat_pengaduan(), buat_admin(), buat_teknisi()
        p.ubah_status(S.DIVERIFIKASI, admin)
        tugas = TugasPemeliharaan(p, teknisi)
        p.ubah_status(S.DITUGASKAN, admin)
        p.pasang_tugas(tugas)
        tugas.mulai()
        p.ubah_status(S.DALAM_PERBAIKAN, teknisi)
        tugas.selesai("Selesai diperbaiki")
        p.ubah_status(S.SELESAI, teknisi, "Selesai diperbaiki")
        self.assertEqual(
            [r.status_baru for r in p.riwayat],
            [S.DIAJUKAN, S.DIVERIFIKASI, S.DITUGASKAN, S.DALAM_PERBAIKAN, S.SELESAI],
        )


class TestPemisahanLapisan(unittest.TestCase):
    def test_models_tidak_impor_flask_atau_sqlite3(self):
        folder = pathlib.Path(__file__).resolve().parents[1] / "app" / "models"
        for berkas in folder.glob("*.py"):
            isi = berkas.read_text(encoding="utf-8")
            for terlarang in (
                "import flask",
                "from flask",
                "import sqlite3",
                "from sqlite3",
            ):
                self.assertNotIn(terlarang, isi, f"{berkas.name} memuat '{terlarang}'")


if __name__ == "__main__":
    unittest.main()
