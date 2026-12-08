"""Model pengguna: Pengguna (abstrak), Pelapor, Admin, Teknisi.
Lapisan model tidak boleh mengimpor flask maupun sqlite3.
"""

import hashlib
import hmac
import os
import re
from abc import ABC, abstractmethod

_POLA_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_ITERASI = 100_000


class Pengguna(ABC):  # inherits from ABC to make it an abstract base class

    def __init__(
        self,
        nama,
        email,
        password=None,
        id_pengguna=None,
        aktif=True,
        password_hash=None,
    ):
        if not nama or not str(nama).strip():
            raise ValueError("Nama tidak boleh kosong.")
        email = (email or "").strip().lower()
        if not _POLA_EMAIL.match(email):
            raise ValueError("Format email tidak valid.")

        self.id_pengguna = id_pengguna
        self.nama = str(nama).strip()
        self.email = email
        self._aktif = bool(aktif)
        self._password_hash = None

        if password is not None:
            self.atur_password(password)
        elif password_hash:
            self._password_hash = password_hash  # Dipakai saat memuat data dari database (hash sudah ada).
        else:
            raise ValueError("Kata sandi tidak boleh kosong.")

    @property
    @abstractmethod  # abstract method to enforce subclasses to implement this property
    def peran(self):
        """Nama peran: 'Pelapor', 'Admin', atau 'Teknisi'."""

    @abstractmethod
    def daftar_menu(self):
        """Daftar menu yang boleh diakses sesuai peran."""

    def atur_password(self, password):
        """Simpan hash PBKDF2-HMAC-SHA256 dengan salt acak, format 'salt$hash'."""
        if not password or not str(password).strip():
            raise ValueError("Kata sandi tidak boleh kosong.")
        salt = os.urandom(16).hex()
        self._password_hash = f"{salt}${self._hitung_hash(password, salt)}"

    def cek_password(self, password):
        if not password or not self._password_hash:
            return False
        salt, hash_tersimpan = self._password_hash.split("$", 1)
        return hmac.compare_digest(self._hitung_hash(password, salt), hash_tersimpan)

    @staticmethod
    def _hitung_hash(password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256", str(password).encode("utf-8"), bytes.fromhex(salt), _ITERASI
        ).hex()

    def aktifkan(self):
        self._aktif = True

    def nonaktifkan(self):
        self._aktif = False

    @property
    def aktif(self):
        return self._aktif

    @property
    def password_hash(self):
        return self._password_hash

    def __repr__(self):
        return f"<{self.peran} {self.email}>"


class Pelapor(Pengguna):
    """Pengguna yang mengajukan pengaduan dan memantau statusnya."""

    @property
    def peran(self):
        return "Pelapor"

    def daftar_menu(
        self,
    ):  # polimorfisme: method ini diimplementasikan berbeda di setiap subclass
        return ["Beranda", "Ajukan Pengaduan", "Pengaduan Saya", "Notifikasi"]


class Admin(Pengguna):
    """Pengguna yang mengelola fasilitas, akun Teknisi, dan memverifikasi pengaduan."""

    @property
    def peran(self):
        return "Admin"

    def daftar_menu(self):
        return [
            "Data Fasilitas",
            "Akun Teknisi",
            "Daftar Pengaduan",
            "Riwayat Pemeliharaan",
        ]


class Teknisi(Pengguna):
    """Pengguna yang menangani tugas pemeliharaan."""

    @property
    def peran(self):
        return "Teknisi"

    def daftar_menu(self):
        return ["Tugas Saya"]
