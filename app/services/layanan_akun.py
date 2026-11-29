"""LayananAkun: registrasi Pelapor, login, dan pengelolaan akun Teknisi.

Rujukan M1: F01-F04, BR01-BR04, BR15, Tabel 7.3, SK01-SK04, SK09.
Logout ditangani oleh sesi pada lapisan routing, bukan di sini.
"""

from app.models.pengguna import Pelapor, Teknisi


class LayananAkun:
    def __init__(self, pengguna_repositori):
        self._pengguna_repositori = pengguna_repositori

    # ----- pemeriksaan bersama -----
    @staticmethod
    def _wajib_admin(oleh):
        if oleh is None or oleh.peran != "Admin":
            raise PermissionError("Hanya Admin yang dapat melakukan tindakan ini.")

    @staticmethod
    def _normalisasi_email(email):
        return (email or "").strip().lower()

    def _pastikan_email_belum_terpakai(self, email, id_pengecualian=None):
        ada = self._pengguna_repositori.cari_berdasarkan_email(email)
        if ada is not None and ada.id_pengguna != id_pengecualian:
            raise ValueError("Email sudah terdaftar.")

    def _ambil_teknisi(self, id_teknisi):
        pengguna = self._pengguna_repositori.ambil_berdasarkan_id(id_teknisi)
        if pengguna is None or pengguna.peran != "Teknisi":
            raise ValueError("Akun Teknisi tidak ditemukan.")
        return pengguna

    # ----- F01: registrasi Pelapor -----
    def registrasi_pelapor(self, nama, email, password):
        """Membuat Pelapor yang langsung aktif tanpa verifikasi email (BR02, BR03)."""
        email = self._normalisasi_email(email)
        pelapor = Pelapor(nama, email, password)  # validasi data oleh model
        self._pastikan_email_belum_terpakai(email)
        return self._pengguna_repositori.simpan(pelapor)

    # ----- F02: login -----
    def login(self, email, password):
        """Pesan galat sama untuk email salah dan kata sandi salah (SK04)."""
        galat = ValueError("Email atau kata sandi salah.")
        pengguna = self._pengguna_repositori.cari_berdasarkan_email(
            self._normalisasi_email(email)
        )
        if pengguna is None or not password or not pengguna.cek_password(password):
            raise galat
        if not pengguna.aktif:  # BR15
            raise ValueError("Akun Anda dinonaktifkan. Hubungi Admin.")
        return pengguna

    # ----- F04: pengelolaan akun Teknisi (hanya Admin) -----
    def buat_akun_teknisi(self, oleh, nama, email, password):
        self._wajib_admin(oleh)
        email = self._normalisasi_email(email)
        teknisi = Teknisi(nama, email, password)
        self._pastikan_email_belum_terpakai(email)
        return self._pengguna_repositori.simpan(teknisi)

    def ubah_akun_teknisi(self, oleh, id_teknisi, nama, email):
        """Mengubah nama dan email Teknisi.

        Pengguna tidak punya method ubah nama/email, jadi objek baru dibuat
        lewat konstruktor (yang memvalidasi data) dengan id, status aktif,
        dan hash kata sandi yang sama, lalu disimpan sebagai UPDATE.
        """
        self._wajib_admin(oleh)
        lama = self._ambil_teknisi(id_teknisi)
        email = self._normalisasi_email(email)
        baru = Teknisi(
            nama,
            email,
            id_pengguna=lama.id_pengguna,
            aktif=lama.aktif,
            password_hash=lama.password_hash,
        )
        self._pastikan_email_belum_terpakai(email, id_pengecualian=lama.id_pengguna)
        return self._pengguna_repositori.simpan(baru)

    def nonaktifkan_akun(self, oleh, id_pengguna):
        """Menonaktifkan akun Teknisi (F04); akun yang nonaktif tidak dapat login (BR15)."""
        self._wajib_admin(oleh)
        try:
            teknisi = self._ambil_teknisi(id_pengguna)
        except ValueError:
            raise ValueError("Hanya akun Teknisi yang dapat dinonaktifkan.")
        teknisi.nonaktifkan()
        return self._pengguna_repositori.simpan(teknisi)

    def daftar_teknisi(self, hanya_aktif=False):
        teknisi = [
            p for p in self._pengguna_repositori.ambil_semua() if p.peran == "Teknisi"
        ]
        if hanya_aktif:
            teknisi = [t for t in teknisi if t.aktif]
        return teknisi
