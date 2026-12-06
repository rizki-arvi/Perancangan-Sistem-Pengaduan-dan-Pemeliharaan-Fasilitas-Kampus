"""B06: pengujian halaman web (alur lengkap, halaman detail, fitur Admin, pencarian, ingat saya)."""

import unittest

from tests.test_web import ADMIN_EMAIL, ADMIN_PASSWORD, DasarTesWeb

TEKNISI_EMAIL = "teknisi@kampus.test"
TEKNISI_PASSWORD = "teknisi123"


class DasarAlur(DasarTesWeb):
    def teks(self, url):
        respons = self.klien.get(url, follow_redirects=True)
        self.assertEqual(respons.status_code, 200)
        return respons.get_data(as_text=True)

    def post(self, url, **data):
        return self.klien.post(url, data=data, follow_redirects=True).get_data(
            as_text=True
        )

    def alur_sampai_selesai(self):
        """Pelapor mengajukan -> Admin verifikasi & tugaskan -> Teknisi mulai, catat, selesai."""
        self.login_sebagai_pelapor()
        self.post(
            "/pelapor/ajukan",
            fasilitas="1",
            kategori="Listrik",
            deskripsi="AC tidak menyala",
        )
        self.klien.get("/logout")
        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        self.post("/admin/pengaduan/1/verifikasi")
        self.post("/admin/pengaduan/1/tugaskan", teknisi="2")
        self.klien.get("/logout")
        self.login(TEKNISI_EMAIL, TEKNISI_PASSWORD)
        self.post("/teknisi/tugas/1/mulai")
        self.post("/teknisi/tugas/1/catatan", isi="Freon habis, sedang diisi ulang")
        self.post("/teknisi/tugas/1/selesai", catatan="Freon diisi, AC normal")
        self.klien.get("/logout")


class TesHalamanPublik(DasarAlur):
    def test_landing_tampil_tanpa_login(self):
        teks = self.teks("/")
        self.assertIn("Layanan Pengaduan Fasilitas Kampus", teks)
        self.assertIn("Buat Laporan Sekarang", teks)

    def test_ingat_saya_membuat_cookie_permanen(self):
        self.registrasi_pelapor()
        respons = self.klien.post(
            "/login",
            data={"email": "sari@demo.test", "password": "pelapor123", "ingat": "1"},
        )
        self.assertIn("Expires=", respons.headers.get("Set-Cookie", ""))

    def test_tanpa_ingat_saya_cookie_sesi_biasa(self):
        self.registrasi_pelapor()
        respons = self.klien.post(
            "/login", data={"email": "sari@demo.test", "password": "pelapor123"}
        )
        self.assertNotIn("Expires=", respons.headers.get("Set-Cookie", ""))

    def test_tombol_buat_laporan_mengarah_ke_form_setelah_login(self):
        self.registrasi_pelapor()
        respons = self.klien.post(
            "/login",
            data={
                "email": "sari@demo.test",
                "password": "pelapor123",
                "next": "ajukan",
            },
        )
        self.assertIn("/pelapor/ajukan", respons.headers["Location"])


class TesHalamanDetail(DasarAlur):
    """Regresi bug M2: catatan progres sempat tampil sebagai tuple datetime mentah."""

    def test_detail_pelapor_menampilkan_catatan_rapi(self):
        self.alur_sampai_selesai()
        self.login_sebagai_pelapor_lagi()
        teks = self.teks("/pelapor/pengaduan/1")
        self.assertIn("Freon habis, sedang diisi ulang", teks)
        self.assertIn("Freon diisi, AC normal", teks)
        self.assertNotIn("datetime.datetime", teks)

    def test_detail_teknisi_dan_admin_tanpa_tuple_mentah(self):
        self.alur_sampai_selesai()
        self.login(TEKNISI_EMAIL, TEKNISI_PASSWORD)
        self.assertNotIn("datetime.datetime", self.teks("/teknisi/tugas/1"))
        self.klien.get("/logout")
        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        teks = self.teks("/admin/pengaduan/1")
        self.assertIn("Freon habis", teks)
        self.assertNotIn("datetime.datetime", teks)

    def login_sebagai_pelapor_lagi(self):
        self.login("sari@demo.test", "pelapor123")


class TesHalamanAdmin(DasarAlur):
    def setUp(self):
        super().setUp()
        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)

    def test_tambah_ubah_nonaktifkan_fasilitas(self):
        teks = self.post(
            "/admin/fasilitas", nama="Kursi 305", lokasi="Gedung C", kondisi="Rusak"
        )
        self.assertIn("Fasilitas berhasil ditambahkan.", teks)
        teks = self.post(
            "/admin/fasilitas/4/ubah",
            nama="Kursi Ruang 305",
            lokasi="Gedung C",
            kondisi="Baik",
        )
        self.assertIn("Kursi Ruang 305", teks)
        teks = self.post("/admin/fasilitas/4/nonaktifkan")
        self.assertIn("dinonaktifkan", teks)

    def test_fasilitas_kosong_ditolak(self):
        teks = self.post(
            "/admin/fasilitas", nama="  ", lokasi="Gedung C", kondisi="Rusak"
        )
        self.assertIn("Nama fasilitas tidak boleh kosong.", teks)

    def test_fasilitas_nonaktif_tidak_muncul_di_form_pelapor(self):
        self.post("/admin/fasilitas/3/nonaktifkan")
        self.klien.get("/logout")
        self.login_sebagai_pelapor()
        self.assertNotIn("Toilet Lantai 1", self.teks("/pelapor/ajukan"))

    def test_buat_dan_nonaktifkan_teknisi(self):
        teks = self.post(
            "/admin/teknisi", nama="Budi", email="budi@kampus.test", password="rahasia1"
        )
        self.assertIn("Akun Teknisi berhasil dibuat.", teks)
        teks = self.post(
            "/admin/teknisi",
            nama="Budi 2",
            email="budi@kampus.test",
            password="rahasia1",
        )
        self.assertIn("Email sudah terdaftar.", teks)
        self.post("/admin/teknisi/3/nonaktifkan")
        self.klien.get("/logout")
        teks = self.post("/login", email="budi@kampus.test", password="rahasia1")
        self.assertIn("Akun Anda dinonaktifkan", teks)

    def test_riwayat_pemeliharaan(self):
        self.klien.get("/logout")
        self.alur_sampai_selesai()
        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        teks = self.teks("/admin/riwayat")
        self.assertIn("Teknisi Demo", teks)
        self.assertIn("AC Ruang 101", teks)
        self.assertIn("Belum ada tugas", self.teks("/admin/riwayat?status=Ditugaskan"))

    def test_status_tidak_dikenal_di_url_tidak_error(self):
        self.assertIn("Daftar Pengaduan", self.teks("/admin/pengaduan?status=Ngawur"))

    def test_menu_admin_semua_tertaut(self):
        teks = self.teks("/admin/pengaduan")
        for rute in (
            "/admin/fasilitas",
            "/admin/teknisi",
            "/admin/pengaduan",
            "/admin/riwayat",
        ):
            self.assertIn(f'href="{rute}"', teks)


class TesPencarianDanStatistik(DasarAlur):
    def test_pencarian_hanya_milik_sendiri(self):
        self.login_sebagai_pelapor()
        self.post(
            "/pelapor/ajukan",
            fasilitas="2",
            kategori="Jaringan",
            deskripsi="Kabel HDMI putus",
        )
        self.klien.get("/logout")
        self.registrasi_pelapor("rina@demo.test", "rahasia1")
        self.login("rina@demo.test", "rahasia1")
        teks = self.teks("/cari?q=HDMI")
        self.assertIn("Tidak ada laporan yang cocok.", teks)

    def test_pencarian_admin_menemukan_laporan(self):
        self.login_sebagai_pelapor()
        self.post(
            "/pelapor/ajukan",
            fasilitas="2",
            kategori="Jaringan",
            deskripsi="Kabel HDMI putus",
        )
        self.klien.get("/logout")
        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        self.assertIn("Kabel HDMI putus", self.teks("/cari?q=hdmi"))

    def test_pencarian_tanpa_login_dialihkan(self):
        self.assertDialihkanKeLogin(self.klien.get("/cari?q=AC"))

    def test_statistik_sidebar(self):
        self.alur_sampai_selesai()
        self.login("sari@demo.test", "pelapor123")
        teks = self.teks("/pelapor/beranda")
        self.assertIn("<strong>1</strong>Masuk", teks)
        self.assertIn("<strong>1</strong>Selesai", teks)
        self.assertIn("<strong>0</strong>Proses", teks)


if __name__ == "__main__":
    unittest.main()
