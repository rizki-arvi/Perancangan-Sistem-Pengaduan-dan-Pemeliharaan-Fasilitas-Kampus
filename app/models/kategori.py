"""Model kategori kerusakan beserta prioritas dan target waktu (Tabel 6.6)."""

from enum import Enum


class Prioritas(Enum):
    TINGGI = "Tinggi"
    SEDANG = "Sedang"
    RENDAH = "Rendah"

    @property
    def bobot(self):
        """Angka urut untuk pengurutan: makin kecil makin mendesak."""
        return {"Tinggi": 0, "Sedang": 1, "Rendah": 2}[self.value]


class KategoriPengaduan:
    """Prioritas dan target waktu penanganan untuk satu jenis kerusakan."""

    def __init__(self, nama, prioritas, target_hari):
        if not nama or not str(nama).strip():
            raise ValueError("Nama kategori tidak boleh kosong.")
        if not isinstance(prioritas, Prioritas):
            raise ValueError("Prioritas harus bernilai anggota Prioritas.")
        if not isinstance(target_hari, int) or target_hari <= 0:
            raise ValueError("Target hari harus bilangan bulat positif.")
        self.nama = str(nama).strip()
        self.prioritas = prioritas
        self.target_hari = target_hari

    def __repr__(self):
        return f"<Kategori {self.nama}>"


# Empat objek tetap sesuai Tabel 6.6. Kategori baru cukup menambah objek (OCP).
DAFTAR_KATEGORI = [
    KategoriPengaduan("Listrik", Prioritas.TINGGI, 2),
    KategoriPengaduan("Sanitasi", Prioritas.TINGGI, 2),
    KategoriPengaduan("Jaringan", Prioritas.SEDANG, 3),
    KategoriPengaduan("Furnitur", Prioritas.RENDAH, 7),
]


def ambil_kategori(nama):
    """Kembalikan kategori bernama `nama`; ValueError bila tidak terdaftar."""
    nama = (nama or "").strip().lower()
    for kategori in DAFTAR_KATEGORI:
        if kategori.nama.lower() == nama:
            return kategori
    raise ValueError("Kategori kerusakan tidak terdaftar.")
