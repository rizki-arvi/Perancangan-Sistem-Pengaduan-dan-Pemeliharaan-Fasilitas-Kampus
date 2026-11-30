"""Uji alur web Flask end-to-end (SK01-SK18 versi ringkas) dengan database sementara."""
import os
import tempfile
import unittest

from app import create_app


class TestAlurWeb(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.remove(self.path)
        self.app = create_app({"DATABASE": self.path, "TESTING": True})

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def _login(self, email, password):
        c = self.app.test_client()
        c.post("/login", data={"email": email, "password": password})
        return c

    def test_alur_lengkap_dan_kasus_negatif(self):
        pel = self.app.test_client()
        r = pel.post("/register", data={"nama": "Sari", "email": "sari@mail.com", "password": "pw"},
                     follow_redirects=True)
        self.assertIn(b"Registrasi berhasil", r.data)
        r = pel.post("/register", data={"nama": "Sari", "email": "sari@mail.com", "password": "pw"},
                     follow_redirects=True)
        self.assertIn(b"Email sudah terdaftar", r.data)                      # SK02
        pel = self._login("sari@mail.com", "pw")
        adm = self._login("admin@kampus.test", "admin123")
        tek = self._login("teknisi@kampus.test", "teknisi123")

        r = pel.post("/pelapor/ajukan", data={"fasilitas": 1, "kategori": "Listrik",
                                              "deskripsi": " "}, follow_redirects=True)
        self.assertIn(b"tidak boleh kosong", r.data)                         # SK06
        r = pel.post("/pelapor/ajukan", data={"fasilitas": 1, "kategori": "Listrik",
                                              "deskripsi": "AC mati"}, follow_redirects=True)
        self.assertIn(b"Diajukan", r.data)                                   # SK05
        r = adm.post("/admin/pengaduan/1/tugaskan", data={"teknisi": 2}, follow_redirects=True)
        self.assertIn(b"tidak valid", r.data)                                # SK13
        self.assertIn(b"diverifikasi", adm.post("/admin/pengaduan/1/verifikasi",
                                                follow_redirects=True).data)  # SK10
        self.assertIn(b"ditugaskan", adm.post("/admin/pengaduan/1/tugaskan", data={"teknisi": 2},
                                              follow_redirects=True).data)    # SK12
        self.assertIn(b"dimulai", tek.post("/teknisi/tugas/1/mulai", follow_redirects=True).data)
        r = tek.post("/teknisi/tugas/1/selesai", data={"catatan": ""}, follow_redirects=True)
        self.assertIn(b"wajib diisi", r.data)                                # SK17
        self.assertIn(b"diselesaikan", tek.post("/teknisi/tugas/1/selesai",
                                                data={"catatan": "MCB diganti"},
                                                follow_redirects=True).data)  # SK16
        self.assertIn(b"Perbaikan selesai", pel.get("/pelapor/notifikasi").data)
        r = pel.get("/admin/pengaduan", follow_redirects=True)
        self.assertIn(b"tidak berhak", r.data)                               # akses di luar peran


if __name__ == "__main__":
    unittest.main()
