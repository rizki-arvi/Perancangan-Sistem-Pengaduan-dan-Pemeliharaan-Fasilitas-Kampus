import os
import tempfile
import unittest

from app.models.galat import AksesDitolak, GalatDomain, TransisiStatusTidakValid
from app.models.pengaduan import StatusPengaduan
from app.repositories.repositori import PencariEmail, Repositori, RepositoriBaca, RepositoriTulis
from app.services.kanal_notifikasi import KanalNotifikasi, NotifikasiLog, NotifikasiWeb
from app.services.layanan_laporan import LayananLaporan
from app.services.layanan_pengaduan import LayananPengaduan
from tests.fake_repositori import RepositoriMemori
from tests.test_layanan import DasarTesLayanan


class HanyaBaca(RepositoriBaca):
    """Pembungkus yang sengaja TIDAK punya simpan(): membuktikan klien cukup RepositoriBaca."""

    def __init__(self, sumber):
        self._sumber = sumber

    def ambil_semua(self):
        return self._sumber.ambil_semua()

    def ambil_berdasarkan_id(self, id_objek):
        return self._sumber.ambil_berdasarkan_id(id_objek)


class KanalMemori(KanalNotifikasi):
    """Kanal uji: menampung notifikasi di list (kanal baru tanpa mengubah layanan)."""

    def __init__(self):
        self.terkirim = []

    def kirim(self, notifikasi):
        self.terkirim.append(notifikasi)


class TesExceptionDomain(DasarTesLayanan):
    def test_loncat_status_melempar_transisi_status_tidak_valid(self):
        p = self.ajukan()
        with self.assertRaises(TransisiStatusTidakValid) as a:
            p.ubah_status(StatusPengaduan.SELESAI, self.admin)
        self.assertIs(a.exception.status_lama, StatusPengaduan.DIAJUKAN)
        self.assertIs(a.exception.status_baru, StatusPengaduan.SELESAI)

    def test_exception_domain_tetap_valueerror_lsp(self):
        p = self.ajukan()
        with self.assertRaises(ValueError):  # kode lama yang menangkap ValueError tetap jalan
            p.ubah_status(StatusPengaduan.SELESAI, self.admin)
        self.assertTrue(issubclass(TransisiStatusTidakValid, GalatDomain))

    def test_akses_ditolak_tetap_permissionerror(self):
        p = self.ajukan()
        with self.assertRaises(AksesDitolak):
            self.pengaduan_svc.verifikasi(self.pelapor, p.id_pengaduan)
        self.assertTrue(issubclass(AksesDitolak, PermissionError))


class TesISP(unittest.TestCase):
    def test_kontrak_repositori_dipecah(self):
        self.assertTrue(issubclass(Repositori, RepositoriBaca))
        self.assertTrue(issubclass(Repositori, RepositoriTulis))
        self.assertFalse(hasattr(RepositoriBaca, "simpan"))
        self.assertFalse(issubclass(Repositori, PencariEmail))

    def test_repositori_hanya_baca_tidak_bisa_dipakai_menyimpan(self):
        self.assertFalse(hasattr(HanyaBaca(RepositoriMemori("id_fasilitas")), "simpan"))


class TesLayananLaporan(DasarTesLayanan):
    def setUp(self):
        super().setUp()
        # ISP: LayananLaporan menerima repositori yang hanya bisa dibaca
        self.laporan = LayananLaporan(HanyaBaca(self.repo_pengaduan), HanyaBaca(self.repo_fasilitas))

    def test_statistik_mengikuti_status(self):
        self.ajukan()
        tolak = self.ajukan(deskripsi="AC berisik")
        self.pengaduan_svc.tolak(self.admin, tolak.id_pengaduan, "Duplikat")
        selesai = self.sampai_dalam_perbaikan()
        self.pengaduan_svc.selesaikan(self.teknisi, selesai.id_pengaduan, "Beres")
        s = self.laporan.statistik(self.pelapor)
        self.assertEqual(s, {"masuk": 3, "selesai": 1, "proses": 1, "ditolak": 1})

    def test_statistik_mengikuti_hak_akses(self):
        self.sampai_ditugaskan()
        self.ajukan(deskripsi="Belum ditugaskan")
        self.assertEqual(self.laporan.statistik(self.teknisi)["masuk"], 1)
        self.assertEqual(self.laporan.statistik(self.teknisi_lain)["masuk"], 0)
        self.assertEqual(self.laporan.statistik(self.admin)["masuk"], 2)

    def test_terbaru_dibatasi_jumlah(self):
        for i in range(5):
            self.ajukan(deskripsi=f"Kerusakan {i}")
        terbaru = self.laporan.terbaru(self.pelapor, 3)
        self.assertEqual([p.deskripsi for p in terbaru], ["Kerusakan 4", "Kerusakan 3", "Kerusakan 2"])

    def test_cari_pengaduan_dan_fasilitas(self):
        self.ajukan(deskripsi="Kabel proyektor putus")
        hasil = self.laporan.cari(self.pelapor, "proyektor")
        self.assertEqual(len(hasil["pengaduan"]), 1)
        hasil = self.laporan.cari(self.pelapor, "gedung a")
        self.assertEqual([f.nama for f in hasil["fasilitas"]], ["AC Ruang 101"])

    def test_cari_tidak_menampilkan_pengaduan_orang_lain(self):
        self.ajukan(deskripsi="Kabel proyektor putus")
        lain = self.akun.registrasi_pelapor("Rina", "rina@demo.test", "rahasia1")
        self.assertEqual(self.laporan.cari(lain, "proyektor")["pengaduan"], [])

    def test_cari_kata_kunci_terlalu_pendek(self):
        with self.assertRaises(ValueError):
            self.laporan.cari(self.pelapor, " a ")

    def test_riwayat_pemeliharaan_khusus_admin(self):
        self.sampai_ditugaskan()
        self.ajukan(deskripsi="Belum ada tugas")
        self.assertEqual(len(self.laporan.riwayat_pemeliharaan(self.admin)), 1)
        self.assertEqual(
            self.laporan.riwayat_pemeliharaan(self.admin, StatusPengaduan.SELESAI), [])
        with self.assertRaises(AksesDitolak):
            self.laporan.riwayat_pemeliharaan(self.pelapor)


class TesKanalNotifikasi(DasarTesLayanan):
    def test_kanal_baru_tanpa_mengubah_layanan_ocp(self):
        kanal = KanalMemori()
        layanan = LayananPengaduan(self.repo_pengaduan, self.repo_fasilitas, self.repo_pengguna,
                                   self.repo_notifikasi, [kanal])
        layanan.buat_pengaduan(self.pelapor, self.fasilitas.id_fasilitas, "Listrik", "AC mati")
        self.assertEqual([n.pesan for n in kanal.terkirim], ["Pengaduan berhasil diajukan."])

    def test_semua_kanal_dipanggil_polimorfisme(self):
        k1, k2 = KanalMemori(), KanalMemori()
        web = NotifikasiWeb(self.repo_notifikasi)
        layanan = LayananPengaduan(self.repo_pengaduan, self.repo_fasilitas, self.repo_pengguna,
                                   self.repo_notifikasi, [web, k1, k2])
        layanan.buat_pengaduan(self.pelapor, self.fasilitas.id_fasilitas, "Listrik", "AC mati")
        self.assertEqual(len(k1.terkirim), 1)
        self.assertEqual(len(k2.terkirim), 1)
        self.assertEqual(len(layanan.daftar_notifikasi(self.pelapor)), 1)

    def test_bawaan_tetap_kanal_web(self):
        self.ajukan()
        self.assertEqual(self.pesan_notifikasi(self.pelapor), ["Pengaduan berhasil diajukan."])

    def test_notifikasi_log_menulis_berkas(self):
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "log", "notifikasi.log")
        layanan = LayananPengaduan(self.repo_pengaduan, self.repo_fasilitas, self.repo_pengguna,
                                   self.repo_notifikasi, [NotifikasiLog(path)])
        p = layanan.buat_pengaduan(self.pelapor, self.fasilitas.id_fasilitas, "Listrik", "AC mati")
        layanan.verifikasi(self.admin, p.id_pengaduan)
        with open(path, encoding="utf-8") as f:
            isi = f.read().splitlines()
        self.assertEqual(len(isi), 2)
        self.assertIn("kepada sari@demo.test: Pengaduan berhasil diajukan.", isi[0])

    def test_kanal_abstrak_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            KanalNotifikasi()


if __name__ == "__main__":
    unittest.main()
