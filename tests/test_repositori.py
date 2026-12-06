"""B02: pengujian repositori SQLite (simpan -> baca ulang dari database sungguhan)."""
import os
import tempfile
import unittest
from functools import partial

from app.database.connection import get_connection, init_db
from app.models.fasilitas import Fasilitas
from app.models.kategori import ambil_kategori
from app.models.notifikasi import Notifikasi
from app.models.pengaduan import Pengaduan, StatusPengaduan
from app.models.pengguna import Admin, Pelapor, Teknisi
from app.models.tugas import TugasPemeliharaan
from app.repositories.repositori import PencariEmail, Repositori
from app.repositories.repositori_fasilitas import FasilitasRepositori
from app.repositories.repositori_notifikasi import NotifikasiRepositori
from app.repositories.repositori_pengaduan import PengaduanRepositori
from app.repositories.repositori_pengguna import PenggunaRepositori


class DasarTesRepositori(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        path = os.path.join(self.folder, "uji.db")
        init_db(path)
        koneksi = partial(get_connection, path)
        self.r_pengguna = PenggunaRepositori(koneksi)
        self.r_fasilitas = FasilitasRepositori(koneksi)
        self.r_pengaduan = PengaduanRepositori(koneksi, self.r_pengguna, self.r_fasilitas)
        self.r_notifikasi = NotifikasiRepositori(koneksi, self.r_pengguna)

        self.admin = self.r_pengguna.simpan(Admin("Admin", "admin@uji.test", "admin123"))
        self.teknisi = self.r_pengguna.simpan(Teknisi("Teknisi", "tek@uji.test", "tek123"))
        self.pelapor = self.r_pengguna.simpan(Pelapor("Sari", "sari@uji.test", "sari123"))
        self.fasilitas = self.r_fasilitas.simpan(Fasilitas("AC 101", "Gedung A", "Rusak"))

    def pengaduan_baru(self, deskripsi="AC mati"):
        p = Pengaduan.ajukan(self.pelapor, self.fasilitas, ambil_kategori("Listrik"), deskripsi)
        return self.r_pengaduan.simpan(p)


class TesKontrak(DasarTesRepositori):
    def test_semua_repositori_sqlite_memenuhi_kontrak(self):
        for repo in (self.r_pengguna, self.r_fasilitas, self.r_pengaduan, self.r_notifikasi):
            self.assertIsInstance(repo, Repositori)
        self.assertIsInstance(self.r_pengguna, PencariEmail)
        self.assertNotIsInstance(self.r_fasilitas, PencariEmail)  # ISP


class TesPenggunaRepositori(DasarTesRepositori):
    def test_simpan_memberi_id_dan_peran_dipulihkan(self):
        muat = self.r_pengguna.ambil_berdasarkan_id(self.teknisi.id_pengguna)
        self.assertIsInstance(muat, Teknisi)
        self.assertTrue(muat.cek_password("tek123"))

    def test_cari_email_tidak_peka_huruf_besar(self):
        self.assertEqual(self.r_pengguna.cari_berdasarkan_email(" SARI@uji.test ").nama, "Sari")
        self.assertIsNone(self.r_pengguna.cari_berdasarkan_email("tidak@ada.test"))

    def test_update_status_aktif(self):
        self.teknisi.nonaktifkan()
        self.r_pengguna.simpan(self.teknisi)
        self.assertFalse(self.r_pengguna.ambil_berdasarkan_id(self.teknisi.id_pengguna).aktif)
        self.assertEqual(len(self.r_pengguna.ambil_semua()), 3)  # update, bukan baris baru


class TesFasilitasRepositori(DasarTesRepositori):
    def test_ubah_dan_nonaktifkan_tersimpan(self):
        self.fasilitas.ubah_data("AC Ruang 101", "Gedung A Lt. 1", "Kurang baik")
        self.fasilitas.nonaktifkan()
        self.r_fasilitas.simpan(self.fasilitas)
        muat = self.r_fasilitas.ambil_berdasarkan_id(self.fasilitas.id_fasilitas)
        self.assertEqual((muat.nama, muat.kondisi, muat.aktif), ("AC Ruang 101", "Kurang baik", False))

    def test_id_tidak_ada_mengembalikan_none(self):
        self.assertIsNone(self.r_fasilitas.ambil_berdasarkan_id(999))


class TesPengaduanRepositori(DasarTesRepositori):
    def test_pengaduan_baru_tersimpan_lengkap(self):
        p = self.pengaduan_baru()
        muat = self.r_pengaduan.ambil_berdasarkan_id(p.id_pengaduan)
        self.assertEqual(muat.status, StatusPengaduan.DIAJUKAN)
        self.assertEqual(muat.kategori.nama, "Listrik")
        self.assertEqual(muat.pelapor.email, "sari@uji.test")
        self.assertEqual(len(muat.riwayat), 1)

    def test_alur_penuh_dengan_tugas_dan_catatan_tersimpan(self):
        p = self.pengaduan_baru()
        p.ubah_status(StatusPengaduan.DIVERIFIKASI, self.admin)
        p.pasang_tugas(TugasPemeliharaan(p, self.teknisi))
        p.ubah_status(StatusPengaduan.DITUGASKAN, self.admin)
        p.tugas.mulai()
        p.ubah_status(StatusPengaduan.DALAM_PERBAIKAN, self.teknisi)
        p.tugas.tambah_catatan("Freon habis")
        p.tugas.selesai("Freon diisi")
        p.ubah_status(StatusPengaduan.SELESAI, self.teknisi)
        self.r_pengaduan.simpan(p)

        muat = self.r_pengaduan.ambil_berdasarkan_id(p.id_pengaduan)
        self.assertEqual(muat.status, StatusPengaduan.SELESAI)
        self.assertEqual([r.status_baru for r in muat.riwayat][-1], StatusPengaduan.SELESAI)
        self.assertEqual(len(muat.riwayat), 5)
        self.assertEqual(muat.tugas.teknisi.id_pengguna, self.teknisi.id_pengguna)
        waktu, isi = muat.tugas.catatan_progres[0]  # format (waktu, isi) dipakai template
        self.assertEqual(isi, "Freon habis")
        self.assertTrue(hasattr(waktu, "strftime"))
        self.assertEqual(muat.tugas.catatan_penyelesaian, "Freon diisi")

    def test_simpan_ulang_tidak_menggandakan_riwayat(self):
        p = self.pengaduan_baru()
        self.r_pengaduan.simpan(p)
        self.r_pengaduan.simpan(p)
        self.assertEqual(len(self.r_pengaduan.ambil_berdasarkan_id(p.id_pengaduan).riwayat), 1)
        self.assertEqual(len(self.r_pengaduan.ambil_semua()), 1)

    def test_alasan_penolakan_tersimpan(self):
        p = self.pengaduan_baru()
        p.ubah_status(StatusPengaduan.DITOLAK, self.admin, "Duplikat")
        self.r_pengaduan.simpan(p)
        self.assertEqual(self.r_pengaduan.ambil_berdasarkan_id(p.id_pengaduan).alasan_penolakan, "Duplikat")


class TesNotifikasiRepositori(DasarTesRepositori):
    def test_simpan_dan_tandai_dibaca(self):
        n = self.r_notifikasi.simpan(Notifikasi(self.pelapor, "Pengaduan diterima"))
        n.tandai_dibaca(self.pelapor)
        self.r_notifikasi.simpan(n)
        muat = self.r_notifikasi.ambil_berdasarkan_id(n.id_notifikasi)
        self.assertTrue(muat.sudah_dibaca)
        self.assertEqual(muat.penerima.email, "sari@uji.test")
        self.assertEqual(len(self.r_notifikasi.ambil_semua()), 1)


if __name__ == "__main__":
    unittest.main()
