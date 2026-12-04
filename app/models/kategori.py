"""Kategori pengaduan dan prioritas.

Menambah kategori baru (OCP): cukup menambah objek ke DAFTAR_KATEGORI;
Pengaduan dan layanan tidak perlu diubah."""

from enums import Enum


class Prioritas(Enum):
    TINGGI = "Tinggi"
    SEDANG = "Sedang"
    RENDAH = "Rendah"

    @property
    def bobot(self):
        """Urutan pengurutan: Tinggi (0) -> Sedang (1) -> Rendah (2)."""
        return list(Prioritas).index(self)


class KategoriPengaduan:
    def __init__(self, nama, prioritas, target_hari):
        if not (nama or "").strip():
            raise ValueError("Nama kategori tidak boleh kosong.")
        if not isinstance(prioritas, Prioritas):
            raise ValueError("Prioritas tidak valid.")
        if not isinstance(target_hari, int) or target_hari <= 0:
            raise ValueError("Target hari harus bilangan bulat positif.")
        self._nama = nama.strip()
        self._prioritas = prioritas
        self._target_hari = target_hari

    nama = property(lambda self: self._nama)
    prioritas = property(lambda self: self._prioritas)
    target_hari = property(lambda self: self._target_hari)


DAFTAR_KATEGORI = [
    KategoriPengaduan("Listrik", Prioritas.TINGGI, 2),
    KategoriPengaduan("Sanitasi", Prioritas.TINGGI, 2),
    KategoriPengaduan("Jaringan", Prioritas.SEDANG, 3),
    KategoriPengaduan("Furnitur", Prioritas.RENDAH, 7),
]


def ambil_kategori(nama):
    for kategori in DAFTAR_KATEGORI:
        if kategori.nama.lower() == (nama or "").strip().lower():
            return kategori
    raise ValueError(f"Kategori '{nama}' tidak terdaftar.")
