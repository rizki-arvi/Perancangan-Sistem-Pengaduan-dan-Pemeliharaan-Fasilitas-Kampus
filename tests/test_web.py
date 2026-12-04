"""Uji lapisan web (routes) memakai Flask test client dan database sementara.

Jalankan dari folder utama proyek:
    python -m unittest tests.test_web -v

Satu method menguji satu skenario, dan setiap method memakai aplikasi serta
database baru (setUp/tearDown) sehingga tes tidak saling bergantung.

Bagian yang bergantung pada kode routes ditaruh di satu tempat (konstanta dan
buat_aplikasi di bawah). Bila nama rute, nama field form, atau cara membuat
aplikasi di repo berbeda, cukup ubah bagian itu.
"""
import os
import tempfile
import unittest

from app import create_app

# --- Sesuaikan dengan routes dan seed di repo -------------------------------
RUTE_LOGIN = "/login"
RUTE_REGISTRASI = "/register"
RUTE_LOGOUT = "/logout"
RUTE_TERPROTEKSI_PELAPOR = "/pelapor/pengaduan"
RUTE_TERPROTEKSI_ADMIN = "/admin/pengaduan"
RUTE_TERPROTEKSI_TEKNISI = "/teknisi/tugas"

FIELD_EMAIL = "email"
FIELD_PASSWORD = "password"
FIELD_NAMA = "nama"

# Akun Admin dari langkah seed di create_app() (isi sesuai seed)
ADMIN_EMAIL = "admin@demo.test"
ADMIN_PASSWORD = "admin123"
# -----------------------------------------------------------------------------

PELAPOR_EMAIL = "sari@demo.test"
PELAPOR_PASSWORD = "pelapor123"


def buat_aplikasi(path_database):
    """Membuat aplikasi uji dengan database sementara."""
    return create_app(
        {"TESTING": True, "SECRET_KEY": "kunci-uji", "DATABASE": path_database}
    )


class DasarTesWeb(unittest.TestCase):
    def setUp(self):
        self._berkas = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self._berkas.close()
        self.app = buat_aplikasi(self._berkas.name)
        self.klien = self.app.test_client()

    def tearDown(self):
        try:
            os.unlink(self._berkas.name)
        except OSError:
            pass

    # ----- pembantu -----
    def registrasi_pelapor(self, email=PELAPOR_EMAIL, password=PELAPOR_PASSWORD):
        return self.klien.post(
            RUTE_REGISTRASI,
            data={FIELD_NAMA: "Sari Pelapor", FIELD_EMAIL: email, FIELD_PASSWORD: password},
        )

    def login(self, email, password):
        return self.klien.post(
            RUTE_LOGIN, data={FIELD_EMAIL: email, FIELD_PASSWORD: password}
        )

    def login_sebagai_pelapor(self):
        self.registrasi_pelapor()
        return self.login(PELAPOR_EMAIL, PELAPOR_PASSWORD)

    def assertDialihkanKeLogin(self, respons):
        self.assertIn(respons.status_code, (301, 302, 303, 307, 308))
        self.assertIn(RUTE_LOGIN, respons.headers["Location"])


class TesLogin(DasarTesWeb):
    def test_login_berhasil_membuka_halaman_pelapor(self):
        self.login_sebagai_pelapor()
        respons = self.klien.get(RUTE_TERPROTEKSI_PELAPOR)
        self.assertEqual(respons.status_code, 200)

    def test_login_kata_sandi_salah_tidak_membuat_sesi(self):
        self.registrasi_pelapor()
        self.login(PELAPOR_EMAIL, "salah")
        self.assertDialihkanKeLogin(self.klien.get(RUTE_TERPROTEKSI_PELAPOR))

    def test_halaman_terproteksi_tanpa_login_dialihkan(self):
        self.assertDialihkanKeLogin(self.klien.get(RUTE_TERPROTEKSI_PELAPOR))


class TesLogout(DasarTesWeb):
    def test_logout_menghapus_sesi(self):
        self.login_sebagai_pelapor()
        with self.klien.session_transaction() as sesi:
            self.assertTrue(len(sesi) > 0)  # ada sesi saat login
        self.klien.get(RUTE_LOGOUT)
        with self.klien.session_transaction() as sesi:
            self.assertEqual(len(sesi), 0)  # sesi bersih setelah logout

    def test_logout_mengarahkan_ke_halaman_login(self):
        self.login_sebagai_pelapor()
        respons = self.klien.get(RUTE_LOGOUT)
        self.assertDialihkanKeLogin(respons)

    def test_setelah_logout_halaman_terproteksi_tidak_dapat_dibuka(self):
        self.login_sebagai_pelapor()
        self.assertEqual(self.klien.get(RUTE_TERPROTEKSI_PELAPOR).status_code, 200)
        self.klien.get(RUTE_LOGOUT)
        self.assertDialihkanKeLogin(self.klien.get(RUTE_TERPROTEKSI_PELAPOR))

    def test_logout_tanpa_login_tidak_error(self):
        respons = self.klien.get(RUTE_LOGOUT)
        self.assertLess(respons.status_code, 500)

    def test_setelah_logout_dapat_login_kembali(self):
        self.login_sebagai_pelapor()
        self.klien.get(RUTE_LOGOUT)
        self.login(PELAPOR_EMAIL, PELAPOR_PASSWORD)
        self.assertEqual(self.klien.get(RUTE_TERPROTEKSI_PELAPOR).status_code, 200)


class TesPembatasanPeran(DasarTesWeb):
    def test_pelapor_tidak_boleh_membuka_halaman_admin(self):
        self.login_sebagai_pelapor()
        respons = self.klien.get(RUTE_TERPROTEKSI_ADMIN)
        self.assertNotEqual(respons.status_code, 200)

    def test_pelapor_tidak_boleh_membuka_halaman_teknisi(self):
        self.login_sebagai_pelapor()
        respons = self.klien.get(RUTE_TERPROTEKSI_TEKNISI)
        self.assertNotEqual(respons.status_code, 200)

    def test_admin_dapat_membuka_halaman_admin(self):
        self.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        self.assertEqual(self.klien.get(RUTE_TERPROTEKSI_ADMIN).status_code, 200)


if __name__ == "__main__":
    unittest.main()