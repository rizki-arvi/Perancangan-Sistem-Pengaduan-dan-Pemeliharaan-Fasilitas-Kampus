"""Daftar foto banner (carousel) di halaman depan dan beranda Pelapor.

Foto diambil otomatis dari folder static/images/slide/, diurutkan menurut nama
berkas. Label diambil dari nama berkas, mis. "02-gedung-hexagonal-universitas-jambi.jpg"
menjadi "Gedung Hexagonal Universitas Jambi". Menambah foto baru cukup dengan
menaruh berkasnya di folder tersebut, tanpa mengubah kode.
"""

import os
import re

FOLDER_SLIDE = os.path.join("images", "slide")
EKSTENSI = (".jpg", ".jpeg", ".png", ".webp")


def label_dari_nama(nama_berkas):
    dasar = os.path.splitext(nama_berkas)[0]
    dasar = re.sub(r"^\d+[-_ ]*", "", dasar)  # buang nomor urut di depan
    return " ".join(kata.capitalize() for kata in re.split(r"[-_ ]+", dasar) if kata)


def daftar_slide(folder_static):
    """Mengembalikan list dict {"berkas": path relatif static, "label": teks}."""
    folder = os.path.join(folder_static, FOLDER_SLIDE)
    if not os.path.isdir(folder):
        return []
    hasil = []
    for nama in sorted(os.listdir(folder)):
        if nama.lower().endswith(EKSTENSI):
            hasil.append(
                {"berkas": f"images/slide/{nama}", "label": label_dari_nama(nama)}
            )
    return hasil
