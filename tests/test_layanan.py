"""Unit test lapisan layanan memakai repositori in-memory (tanpa SQLite).

Jalankan dari folder utama proyek:
    python -m unittest tests.test_layanan -v

Hasil yang diharapkan mengikuti kolom "Hasil yang Diharapkan" pada
M1 Bab 8.4 (SK01-SK19).
"""
import unittest

from app.models.pengguna import Admin
from app.models.pengaduan import StatusPengaduan
from app.repositories.repositori import Repositori
from app.services.layanan_akun import LayananAkun
from app.services.layanan_fasilitas import LayananFasilitas
from app.services.layanan_pengaduan import LayananPengaduan
from tests.fake_repositori import PenggunaRepositoriMemori, RepositoriMemori


class DasarTesLayanan(unittest.TestCase):
    """Menyiapkan repositori memori, tiga layanan, dan data awal."""

    def setUp(self):
        self.repo_pengguna = PenggunaRepositoriMemori()
        self.repo_fasilitas = RepositoriMemori("id_fasilitas")
        self.repo_pengaduan = RepositoriMemori("id_pengaduan")
        self.repo_notifikasi = RepositoriMemori("id_notifikasi")

        self.akun = LayananAkun(self.repo_pengguna)
        self.fasilitas_svc = LayananFasilitas(self.repo_fasilitas)
        self.pengaduan_svc = LayananPengaduan(
            self.repo_pengaduan,
            self.repo_fasilitas,
            self.repo_pengguna,
            self.repo_notifikasi,
        )

        # Akun Admin disediakan sejak awal (BR04)
        self.admin = self.repo_pengguna.simpan(
            Admin("Admin Demo", "admin@demo.test", "admin123")
        )
        self.teknisi = self.akun.buat_akun_teknisi(
            self.admin, "Budi Teknisi", "budi@demo.test", "teknisi123"
        )
        self.teknisi_lain = self.akun.buat_akun_teknisi(
            self.admin, "Citra Teknisi", "citra@demo.test", "teknisi456"
        )
        self.pelapor = self.akun.registrasi_pelapor(
            "Sari Pelapor", "sari@demo.test", "pelapor123"
        )
        self.fasilitas = self.fasilitas_svc.tambah_fasilitas(
            self.admin, "AC Ruang 101", "Gedung A", "Baik"
        )

    # ----- pembantu -----
    def ajukan(self, kategori="Listrik", deskripsi="AC tidak dingin"):
        return self.pengaduan_svc.buat_pengaduan(
            self.pelapor, self.fasilitas.id_fasilitas, kategori, deskripsi
        )

    def sampai_diverifikasi(self, **kw):
        pengaduan = self.ajukan(**kw)
        return self.pengaduan_svc.verifikasi(self.admin, pengaduan.id_pengaduan)

    def sampai_ditugaskan(self):
        pengaduan = self.sampai_diverifikasi()
        return self.pengaduan_svc.tugaskan(
            self.admin, pengaduan.id_pengaduan, self.teknisi.id_pengguna
        )

    def sampai_dalam_perbaikan(self):
        pengaduan = self.sampai_ditugaskan()
        return self.pengaduan_svc.mulai_perbaikan(self.teknisi, pengaduan.id_pengaduan)

    def pesan_notifikasi(self, pengguna):
        return [n.pesan for n in self.pengaduan_svc.daftar_notifikasi(pengguna)]


class TesLayananAkun(DasarTesLayanan):
    def test_sk01_registrasi_pelapor_valid(self):
        pelapor = self.akun.registrasi_pelapor("Dina", "dina@demo.test", "rahasia1")
        self.assertEqual(pelapor.peran, "Pelapor")
        self.assertTrue(pelapor.aktif)  # langsung aktif (BR03)
        self.assertIsNotNone(pelapor.id_pengguna)
        self.assertIsNotNone(self.repo_pengguna.cari_berdasarkan_email("dina@demo.test"))

    def test_sk02_registrasi_email_ganda_atau_data_tidak_lengkap(self):
        with self.assertRaises(ValueError):
            self.akun.registrasi_pelapor("Sari Lain", "sari@demo.test", "abc12345")
        with self.assertRaises(ValueError):
            self.akun.registrasi_pelapor("", "baru@demo.test", "abc12345")
        jumlah_pelapor = [
            p for p in self.repo_pengguna.ambil_semua() if p.peran == "Pelapor"
        ]
        self.assertEqual(len(jumlah_pelapor), 1)  # tidak ada akun baru dibuat

    def test_sk03_login_berhasil(self):
        pengguna = self.akun.login("sari@demo.test", "pelapor123")
        self.assertEqual(pengguna.id_pengguna, self.pelapor.id_pengguna)

    def test_sk04_login_kata_sandi_atau_email_salah_pesan_sama(self):
        with self.assertRaises(ValueError) as a:
            self.akun.login("sari@demo.test", "salah")
        with self.assertRaises(ValueError) as b:
            self.akun.login("tidakada@demo.test", "pelapor123")
        self.assertEqual(str(a.exception), str(b.exception))

    def test_sk04_login_akun_nonaktif_ditolak(self):
        self.akun.nonaktifkan_akun(self.admin, self.teknisi.id_pengguna)
        with self.assertRaises(ValueError):
            self.akun.login("budi@demo.test", "teknisi123")

    def test_sk09_kelola_akun_teknisi_hanya_admin(self):
        with self.assertRaises(PermissionError):
            self.akun.buat_akun_teknisi(self.pelapor, "X", "x@demo.test", "abc12345")
        with self.assertRaises(PermissionError):
            self.akun.nonaktifkan_akun(self.teknisi, self.teknisi_lain.id_pengguna)

    def test_sk09_ubah_dan_nonaktifkan_teknisi(self):
        self.akun.ubah_akun_teknisi(
            self.admin, self.teknisi.id_pengguna, "Budi Baru", "budi.baru@demo.test"
        )
        diubah = self.repo_pengguna.ambil_berdasarkan_id(self.teknisi.id_pengguna)
        self.assertEqual(diubah.nama, "Budi Baru")
        self.assertEqual(diubah.email, "budi.baru@demo.test")
        self.assertTrue(diubah.cek_password("teknisi123"))  # kata sandi tetap
        with self.assertRaises(ValueError):  # email milik teknisi lain
            self.akun.ubah_akun_teknisi(
                self.admin, self.teknisi.id_pengguna, "Budi", "citra@demo.test"
            )
        self.akun.nonaktifkan_akun(self.admin, self.teknisi.id_pengguna)
        aktif = self.akun.daftar_teknisi(hanya_aktif=True)
        self.assertEqual([t.id_pengguna for t in aktif], [self.teknisi_lain.id_pengguna])
        self.assertEqual(len(self.akun.daftar_teknisi()), 2)


class TesLayananFasilitas(DasarTesLayanan):
    def test_sk08_hanya_admin_boleh_mengubah(self):
        with self.assertRaises(PermissionError):
            self.fasilitas_svc.tambah_fasilitas(self.pelapor, "Meja", "Gedung B", "Baik")
        with self.assertRaises(PermissionError):
            self.fasilitas_svc.nonaktifkan_fasilitas(
                self.teknisi, self.fasilitas.id_fasilitas
            )

    def test_sk08_ubah_dan_nonaktifkan_tanpa_menghapus(self):
        self.fasilitas_svc.ubah_fasilitas(
            self.admin, self.fasilitas.id_fasilitas, "AC 101", "Gedung A", "Rusak"
        )
        self.fasilitas_svc.nonaktifkan_fasilitas(self.admin, self.fasilitas.id_fasilitas)
        self.assertEqual(len(self.fasilitas_svc.daftar_fasilitas()), 1)  # tidak dihapus (BR14)
        self.assertEqual(self.fasilitas_svc.daftar_fasilitas(hanya_aktif=True), [])
        with self.assertRaises(ValueError):
            self.fasilitas_svc.tambah_fasilitas(self.admin, "", "Gedung B", "Baik")


class TesLayananPengaduan(DasarTesLayanan):
    def test_sk05_pengaduan_valid_riwayat_dan_notifikasi(self):
        pengaduan = self.ajukan()
        self.assertEqual(pengaduan.status, StatusPengaduan.DIAJUKAN)  # BR06
        self.assertEqual(pengaduan.prioritas.value, "Tinggi")
        self.assertEqual(pengaduan.target_hari, 2)
        self.assertEqual(len(pengaduan.riwayat), 1)
        self.assertIsNone(pengaduan.riwayat[0].status_lama)
        self.assertEqual(self.pesan_notifikasi(self.pelapor), ["Pengaduan berhasil diajukan."])

    def test_sk06_deskripsi_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            self.ajukan(deskripsi="   ")
        self.assertEqual(self.repo_pengaduan.ambil_semua(), [])

    def test_sk06_fasilitas_nonaktif_tidak_ditemukan_atau_kategori_salah(self):
        self.fasilitas_svc.nonaktifkan_fasilitas(self.admin, self.fasilitas.id_fasilitas)
        with self.assertRaises(ValueError):  # BR17
            self.ajukan()
        with self.assertRaises(ValueError):  # fasilitas tidak ditemukan
            self.pengaduan_svc.buat_pengaduan(self.pelapor, 999, "Listrik", "Rusak")
        self.fasilitas_svc.tambah_fasilitas(self.admin, "Meja", "Gedung B", "Baik")
        with self.assertRaises(ValueError):  # kategori tidak terdaftar
            self.pengaduan_svc.buat_pengaduan(self.pelapor, 2, "Taman", "Rusak")
        self.assertEqual(self.repo_pengaduan.ambil_semua(), [])

    def test_hanya_pelapor_boleh_mengajukan(self):
        with self.assertRaises(PermissionError):
            self.pengaduan_svc.buat_pengaduan(
                self.admin, self.fasilitas.id_fasilitas, "Listrik", "Rusak"
            )

    def test_sk10_verifikasi_dan_urutan_prioritas(self):
        self.ajukan(kategori="Furnitur", deskripsi="Kursi patah")
        self.ajukan(kategori="Listrik", deskripsi="Lampu mati")
        self.ajukan(kategori="Jaringan", deskripsi="Wi-Fi putus")
        daftar = self.pengaduan_svc.daftar_pengaduan(self.admin)
        self.assertEqual(
            [p.kategori.nama for p in daftar], ["Listrik", "Jaringan", "Furnitur"]
        )
        diverifikasi = self.pengaduan_svc.verifikasi(self.admin, daftar[0].id_pengaduan)
        self.assertEqual(diverifikasi.status, StatusPengaduan.DIVERIFIKASI)
        self.assertEqual(len(diverifikasi.riwayat), 2)
        self.assertIn("Pengaduan telah diverifikasi Admin.", self.pesan_notifikasi(self.pelapor))

    def test_sk11_tolak_tanpa_alasan_ditolak(self):
        pengaduan = self.ajukan()
        with self.assertRaises(ValueError):
            self.pengaduan_svc.tolak(self.admin, pengaduan.id_pengaduan, "  ")
        self.assertEqual(pengaduan.status, StatusPengaduan.DIAJUKAN)

    def test_sk11_tolak_dengan_alasan_dan_tidak_dapat_dilanjutkan(self):
        pengaduan = self.ajukan()
        ditolak = self.pengaduan_svc.tolak(self.admin, pengaduan.id_pengaduan, "Laporan ganda")
        self.assertEqual(ditolak.status, StatusPengaduan.DITOLAK)
        self.assertEqual(ditolak.alasan_penolakan, "Laporan ganda")
        self.assertIn(
            "Pengaduan ditolak. Alasan: Laporan ganda", self.pesan_notifikasi(self.pelapor)
        )
        with self.assertRaises(ValueError):  # BR08
            self.pengaduan_svc.tugaskan(
                self.admin, pengaduan.id_pengaduan, self.teknisi.id_pengguna
            )

    def test_sk12_tugaskan_teknisi(self):
        pengaduan = self.sampai_ditugaskan()
        self.assertEqual(pengaduan.status, StatusPengaduan.DITUGASKAN)
        self.assertIsNotNone(pengaduan.tugas)
        self.assertEqual(pengaduan.tugas.teknisi.id_pengguna, self.teknisi.id_pengguna)
        self.assertEqual(len(pengaduan.riwayat), 3)
        self.assertIn(
            "Pengaduan telah ditugaskan kepada teknisi Budi Teknisi.",
            self.pesan_notifikasi(self.pelapor),
        )

    def test_br16_teknisi_nonaktif_tidak_bisa_ditugaskan(self):
        """BR16: teknisi nonaktif ditolak; status, tugas, dan notifikasi tidak berubah."""
        pengaduan = self.sampai_diverifikasi()
        self.akun.nonaktifkan_akun(self.admin, self.teknisi.id_pengguna)
        jumlah_notif = len(self.pesan_notifikasi(self.pelapor))
        jumlah_riwayat = len(pengaduan.riwayat)
        with self.assertRaises(ValueError) as ctx:
            self.pengaduan_svc.tugaskan(
                self.admin, pengaduan.id_pengaduan, self.teknisi.id_pengguna
            )
        self.assertIn("tidak aktif", str(ctx.exception))
        self.assertIsNone(pengaduan.tugas)
        self.assertEqual(pengaduan.status, StatusPengaduan.DIVERIFIKASI)
        self.assertEqual(len(pengaduan.riwayat), jumlah_riwayat)
        self.assertEqual(len(self.pesan_notifikasi(self.pelapor)), jumlah_notif)

    def test_br16_teknisi_aktif_lain_tetap_bisa_ditugaskan(self):
        """Setelah satu teknisi dinonaktifkan, teknisi aktif lain tetap dapat dipilih."""
        pengaduan = self.sampai_diverifikasi()
        self.akun.nonaktifkan_akun(self.admin, self.teknisi.id_pengguna)
        ditugaskan = self.pengaduan_svc.tugaskan(
            self.admin, pengaduan.id_pengaduan, self.teknisi_lain.id_pengguna
        )
        self.assertEqual(ditugaskan.status, StatusPengaduan.DITUGASKAN)
        self.assertEqual(
            ditugaskan.tugas.teknisi.id_pengguna, self.teknisi_lain.id_pengguna
        )

    def test_sk12_pengguna_bukan_teknisi_ditolak(self):
        pengaduan = self.sampai_diverifikasi()
        with self.assertRaises(ValueError):  # Pelapor bukan Teknisi
            self.pengaduan_svc.tugaskan(
                self.admin, pengaduan.id_pengaduan, self.pelapor.id_pengguna
            )
        self.assertIsNone(pengaduan.tugas)
        self.assertEqual(pengaduan.status, StatusPengaduan.DIVERIFIKASI)

    def test_sk12_satu_pengaduan_satu_tugas(self):
        pengaduan = self.sampai_ditugaskan()
        with self.assertRaises(ValueError):
            self.pengaduan_svc.tugaskan(
                self.admin, pengaduan.id_pengaduan, self.teknisi_lain.id_pengguna
            )

    def test_sk13_tugaskan_sebelum_verifikasi_ditolak(self):
        pengaduan = self.ajukan()
        with self.assertRaises(ValueError):
            self.pengaduan_svc.tugaskan(
                self.admin, pengaduan.id_pengaduan, self.teknisi.id_pengguna
            )
        self.assertEqual(pengaduan.status, StatusPengaduan.DIAJUKAN)
        self.assertIsNone(pengaduan.tugas)  # tugas tidak dibuat

    def test_sk13_loncat_status_ditolak(self):
        pengaduan = self.sampai_diverifikasi()
        with self.assertRaises(ValueError):  # verifikasi dua kali
            self.pengaduan_svc.verifikasi(self.admin, pengaduan.id_pengaduan)
        with self.assertRaises(PermissionError):  # Diverifikasi -> Dalam Perbaikan tanpa tugas
            self.pengaduan_svc.mulai_perbaikan(self.teknisi, pengaduan.id_pengaduan)
        with self.assertRaises(ValueError):  # Ditugaskan -> Selesai tidak langsung
            ditugaskan = self.pengaduan_svc.tugaskan(
                self.admin, pengaduan.id_pengaduan, self.teknisi.id_pengguna
            )
            self.pengaduan_svc.selesaikan(self.teknisi, ditugaskan.id_pengaduan, "Selesai")
        self.assertEqual(pengaduan.status, StatusPengaduan.DITUGASKAN)

    def test_sk13_pelapor_dan_teknisi_tidak_boleh_memverifikasi(self):
        pengaduan = self.ajukan()
        with self.assertRaises(PermissionError):
            self.pengaduan_svc.verifikasi(self.pelapor, pengaduan.id_pengaduan)
        with self.assertRaises(PermissionError):
            self.pengaduan_svc.tolak(self.teknisi, pengaduan.id_pengaduan, "Alasan")
        self.assertEqual(pengaduan.status, StatusPengaduan.DIAJUKAN)

    def test_sk14_teknisi_hanya_melihat_tugasnya(self):
        pengaduan = self.sampai_ditugaskan()
        self.ajukan(deskripsi="Proyektor rusak")  # belum ditugaskan ke siapa pun
        milik_budi = self.pengaduan_svc.daftar_pengaduan(self.teknisi)
        self.assertEqual([p.id_pengaduan for p in milik_budi], [pengaduan.id_pengaduan])
        self.assertEqual(self.pengaduan_svc.daftar_pengaduan(self.teknisi_lain), [])

    def test_pelapor_hanya_melihat_pengaduan_miliknya(self):
        self.ajukan()
        pelapor_lain = self.akun.registrasi_pelapor("Eko", "eko@demo.test", "abc12345")
        self.assertEqual(self.pengaduan_svc.daftar_pengaduan(pelapor_lain), [])
        self.assertEqual(len(self.pengaduan_svc.daftar_pengaduan(self.pelapor)), 1)
        pengaduan = self.repo_pengaduan.ambil_semua()[0]
        with self.assertRaises(PermissionError):
            self.pengaduan_svc.ambil_pengaduan(pelapor_lain, pengaduan.id_pengaduan)

    def test_sk15_mulai_perbaikan_dan_catatan_tanpa_ubah_status(self):
        pengaduan = self.sampai_ditugaskan()
        pengaduan = self.pengaduan_svc.mulai_perbaikan(self.teknisi, pengaduan.id_pengaduan)
        self.assertEqual(pengaduan.status, StatusPengaduan.DALAM_PERBAIKAN)
        self.assertIsNotNone(pengaduan.tugas.tanggal_mulai)
        jumlah_notif = len(self.pesan_notifikasi(self.pelapor))
        jumlah_riwayat = len(pengaduan.riwayat)
        self.pengaduan_svc.tambah_catatan(self.teknisi, pengaduan.id_pengaduan, "Ganti kapasitor")
        self.assertEqual(pengaduan.tugas.catatan_progres, ["Ganti kapasitor"])
        self.assertEqual(pengaduan.status, StatusPengaduan.DALAM_PERBAIKAN)
        self.assertEqual(len(pengaduan.riwayat), jumlah_riwayat)
        self.assertEqual(len(self.pesan_notifikasi(self.pelapor)), jumlah_notif)
        self.assertIn("Perbaikan sedang dikerjakan.", self.pesan_notifikasi(self.pelapor))

    def test_catatan_sebelum_mulai_ditolak(self):
        pengaduan = self.sampai_ditugaskan()
        with self.assertRaises(ValueError):
            self.pengaduan_svc.tambah_catatan(self.teknisi, pengaduan.id_pengaduan, "Terlalu dini")

    def test_sk16_selesaikan_dengan_catatan(self):
        pengaduan = self.sampai_dalam_perbaikan()
        pengaduan = self.pengaduan_svc.selesaikan(
            self.teknisi, pengaduan.id_pengaduan, "AC sudah normal"
        )
        self.assertEqual(pengaduan.status, StatusPengaduan.SELESAI)
        self.assertEqual(pengaduan.tugas.catatan_penyelesaian, "AC sudah normal")
        self.assertIsNotNone(pengaduan.tugas.tanggal_selesai)
        self.assertEqual(len(pengaduan.riwayat), 5)
        self.assertIn(
            "Perbaikan selesai. Catatan: AC sudah normal", self.pesan_notifikasi(self.pelapor)
        )
        selesai = self.pengaduan_svc.daftar_pengaduan(self.admin, status=StatusPengaduan.SELESAI)
        self.assertEqual(len(selesai), 1)  # bahan F14

    def test_sk17_selesaikan_tanpa_catatan_ditolak(self):
        pengaduan = self.sampai_dalam_perbaikan()
        for catatan in ("", "   ", None):
            with self.assertRaises(ValueError):
                self.pengaduan_svc.selesaikan(self.teknisi, pengaduan.id_pengaduan, catatan)
        self.assertEqual(pengaduan.status, StatusPengaduan.DALAM_PERBAIKAN)
        self.assertIsNone(pengaduan.tugas.tanggal_selesai)

    def test_sk18_teknisi_lain_tidak_boleh_mengakses_atau_memperbarui(self):
        pengaduan = self.sampai_ditugaskan()
        id_p = pengaduan.id_pengaduan
        with self.assertRaises(PermissionError):
            self.pengaduan_svc.ambil_pengaduan(self.teknisi_lain, id_p)
        with self.assertRaises(PermissionError):
            self.pengaduan_svc.mulai_perbaikan(self.teknisi_lain, id_p)
        with self.assertRaises(PermissionError):
            self.pengaduan_svc.tambah_catatan(self.teknisi_lain, id_p, "Catatan")
        with self.assertRaises(PermissionError):
            self.pengaduan_svc.selesaikan(self.teknisi_lain, id_p, "Selesai")
        self.assertEqual(pengaduan.status, StatusPengaduan.DITUGASKAN)

    def test_notifikasi_daftar_dan_tandai_dibaca(self):
        self.ajukan()
        notif = self.pengaduan_svc.daftar_notifikasi(self.pelapor)[0]
        self.assertFalse(notif.sudah_dibaca)
        self.assertEqual(self.pengaduan_svc.daftar_notifikasi(self.admin), [])
        with self.assertRaises(PermissionError):  # bukan penerima
            self.pengaduan_svc.tandai_dibaca(self.admin, notif.id_notifikasi)
        self.pengaduan_svc.tandai_dibaca(self.pelapor, notif.id_notifikasi)
        self.assertTrue(notif.sudah_dibaca)


class TesGantiRepositori(DasarTesLayanan):
    """Bukti DIP: layanan berjalan penuh dengan repositori pengganti SQLite."""

    def test_repositori_memori_memenuhi_kontrak_repositori(self):
        for repo in (
            self.repo_pengguna,
            self.repo_fasilitas,
            self.repo_pengaduan,
            self.repo_notifikasi,
        ):
            self.assertIsInstance(repo, Repositori)

    def test_alur_utama_sk05_sampai_sk16_dengan_repositori_memori(self):
        pengaduan = self.sampai_dalam_perbaikan()
        self.pengaduan_svc.tambah_catatan(self.teknisi, pengaduan.id_pengaduan, "Cek unit")
        self.pengaduan_svc.selesaikan(self.teknisi, pengaduan.id_pengaduan, "Selesai diperbaiki")
        tersimpan = self.repo_pengaduan.ambil_berdasarkan_id(pengaduan.id_pengaduan)
        self.assertEqual(tersimpan.status, StatusPengaduan.SELESAI)
        self.assertEqual(
            [r.status_baru for r in tersimpan.riwayat],
            [
                StatusPengaduan.DIAJUKAN,
                StatusPengaduan.DIVERIFIKASI,
                StatusPengaduan.DITUGASKAN,
                StatusPengaduan.DALAM_PERBAIKAN,
                StatusPengaduan.SELESAI,
            ],
        )
        self.assertEqual(len(self.pesan_notifikasi(self.pelapor)), 5)


if __name__ == "__main__":
    unittest.main()