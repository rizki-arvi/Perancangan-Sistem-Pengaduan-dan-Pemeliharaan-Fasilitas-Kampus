from abc import ABC, abstractmethod


# RepositoriBaca  : untuk klien yang hanya membaca data (mis. LayananLaporan).
class RepositoriBaca(ABC):
    @abstractmethod
    def ambil_semua(self):
        """Mengembalikan list semua objek."""

    @abstractmethod
    def ambil_berdasarkan_id(self, id_objek):
        """Mengembalikan objek atau None."""


# RepositoriTulis : untuk klien yang hanya menyimpan data.
class RepositoriTulis(ABC):
    @abstractmethod
    def simpan(self, objek):
        """INSERT bila id None, UPDATE bila sudah ada. Mengembalikan objek dengan id terisi."""


# Repositori      : gabungan keduanya, diimplementasikan semua repositori SQLite.
class Repositori(RepositoriBaca, RepositoriTulis):
    """Repositori lengkap: baca dan tulis."""


# PencariEmail    : method khusus yang hanya dibutuhkan LayananAkun.
class PencariEmail(ABC):
    @abstractmethod
    def cari_berdasarkan_email(self, email):
        """Mengembalikan pengguna dengan email tersebut atau None."""
