import os
from abc import ABC, abstractmethod


class KanalNotifikasi(ABC):
    @abstractmethod
    def kirim(self, notifikasi):
        """Menyampaikan satu objek Notifikasi kepada penerimanya."""


class NotifikasiWeb(KanalNotifikasi):
    """Menyimpan notifikasi agar tampil di halaman Notifikasi Pelapor."""

    def __init__(self, notifikasi_repositori):
        self._repositori = notifikasi_repositori  # cukup RepositoriTulis

    def kirim(self, notifikasi):
        self._repositori.simpan(notifikasi)


class NotifikasiLog(KanalNotifikasi):
    """Mencatat setiap notifikasi ke berkas log teks sebagai jejak audit."""

    def __init__(self, path_berkas):
        self._path = path_berkas

    def kirim(self, notifikasi):
        folder = os.path.dirname(self._path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        baris = (
            f"[{notifikasi.waktu:%Y-%m-%d %H:%M:%S}] "
            f"kepada {notifikasi.penerima.email}: {notifikasi.pesan}\n"
        )
        with open(self._path, "a", encoding="utf-8") as berkas:
            berkas.write(baris)
