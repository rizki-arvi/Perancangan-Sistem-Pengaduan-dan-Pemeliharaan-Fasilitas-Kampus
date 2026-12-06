"""Banner carousel: daftar foto diambil otomatis dari static/images/slide/."""

import os
import tempfile
import unittest

from app.routes.slide import daftar_slide, label_dari_nama
from tests.test_halaman import DasarAlur


class TesDaftarSlide(unittest.TestCase):
    def test_label_dari_nama_berkas(self):
        self.assertEqual(
            label_dari_nama("02-gedung-hexagonal-universitas-jambi.jpg"),
            "Gedung Hexagonal Universitas Jambi",
        )
        self.assertEqual(label_dari_nama("lab_komputer.png"), "Lab Komputer")

    def test_urut_menurut_nama_dan_hanya_gambar(self):
        with tempfile.TemporaryDirectory() as static:
            folder = os.path.join(static, "images", "slide")
            os.makedirs(folder)
            for nama in ("02-b.jpg", "01-a.png", "catatan.txt", ".gitkeep"):
                open(os.path.join(folder, nama), "w").close()
            hasil = daftar_slide(static)
        self.assertEqual(
            [s["berkas"] for s in hasil],
            ["images/slide/01-a.png", "images/slide/02-b.jpg"],
        )
        self.assertEqual(hasil[0]["label"], "A")

    def test_folder_tidak_ada_mengembalikan_daftar_kosong(self):
        with tempfile.TemporaryDirectory() as static:
            self.assertEqual(daftar_slide(static), [])


class TesHalamanCarousel(DasarAlur):
    def test_landing_menampilkan_semua_slide(self):
        teks = self.teks("/")
        self.assertIn("data-carousel", teks)
        self.assertEqual(teks.count('class="slide'), 3)
        self.assertIn("Gedung Hexagonal Universitas Jambi", teks)

    def test_beranda_pelapor_menampilkan_carousel(self):
        self.login_sebagai_pelapor()
        teks = self.teks("/pelapor/beranda")
        self.assertIn("data-carousel", teks)
        self.assertIn("Layanan Pengaduan Fasilitas Kampus", teks)

    def test_berkas_slide_bisa_diunduh(self):
        respons = self.klien.get(
            "/static/images/slide/02-gedung-hexagonal-universitas-jambi.jpg"
        )
        self.assertEqual(respons.status_code, 200)
        respons.close()


if __name__ == "__main__":
    unittest.main()
