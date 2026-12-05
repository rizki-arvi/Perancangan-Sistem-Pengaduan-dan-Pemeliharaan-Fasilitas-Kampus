"""Repositori abstrak: hanya tiga method umum (ISP).

Method khusus (mis. cari_berdasarkan_email) hanya ada di subclass yang membutuhkannya.
"""
from abc import ABC, abstractmethod


class Repositori(ABC):
    @abstractmethod
    def simpan(self, objek):
        """INSERT bila id None, UPDATE bila sudah ada. Mengembalikan objek dengan id terisi."""

    @abstractmethod
    def ambil_semua(self):
        """Mengembalikan list semua objek."""

    @abstractmethod
    def ambil_berdasarkan_id(self, id_objek):
        """Mengembalikan objek atau None."""
