"""Model TugasPemeliharaan.

Method di sini TIDAK mengubah status pengaduan; itu tugas lapisan layanan.
"""

from datetime import datetime


class TugasPemeliharaan:
    """Satu penugasan teknisi untuk satu pengaduan."""

    def __init__(
        self,
        pengaduan,
        teknisi,
        id_tugas=None,
        tanggal_penugasan=None,
        tanggal_mulai=None,
        tanggal_selesai=None,
        catatan_penyelesaian="",
        catatan_progres=None,
    ):
        if pengaduan is None:
            raise ValueError("Tugas harus terkait dengan pengaduan.")
        if teknisi is None or teknisi.peran != "Teknisi":
            raise ValueError("Tugas pemeliharaan hanya dapat diberikan kepada Teknisi.")

        self.id_tugas = id_tugas
        self._pengaduan = pengaduan
        self._teknisi = teknisi
        self._tanggal_penugasan = tanggal_penugasan or datetime.now()
        self._tanggal_mulai = tanggal_mulai
        self._tanggal_selesai = tanggal_selesai
        self._catatan_penyelesaian = catatan_penyelesaian or ""
        self._catatan_progres = list(catatan_progres) if catatan_progres else []

    @property
    def pengaduan(self):
        return self._pengaduan

    @property
    def teknisi(self):
        return self._teknisi

    @property
    def tanggal_penugasan(self):
        return self._tanggal_penugasan

    @property
    def tanggal_mulai(self):
        return self._tanggal_mulai

    @property
    def tanggal_selesai(self):
        return self._tanggal_selesai

    @property
    def catatan_penyelesaian(self):
        return self._catatan_penyelesaian

    @property
    def catatan_progres(self):
        """Salinan list (berisi teks catatan)."""
        return list(self._catatan_progres)

    @property
    def sudah_dimulai(self):
        return self._tanggal_mulai is not None

    @property
    def sudah_selesai(self):
        return self._tanggal_selesai is not None

    def mulai(self):
        if self.sudah_selesai:
            raise ValueError("Tugas sudah selesai.")
        if self.sudah_dimulai:
            raise ValueError("Tugas sudah dimulai sebelumnya.")
        self._tanggal_mulai = datetime.now()

    def tambah_catatan(self, isi):
        """Catatan progres hanya boleh setelah mulai() dan sebelum selesai()."""
        if not self.sudah_dimulai:
            raise ValueError(
                "Catatan progres hanya dapat ditambahkan setelah perbaikan dimulai."
            )
        if self.sudah_selesai:
            raise ValueError(
                "Tugas sudah selesai; catatan progres tidak dapat ditambahkan."
            )
        if not isi or not str(isi).strip():
            raise ValueError("Catatan progres tidak boleh kosong.")
        self._catatan_progres.append(str(isi).strip())

    def selesai(self, catatan):
        if not self.sudah_dimulai:
            raise ValueError("Tugas tidak dapat diselesaikan sebelum dimulai.")
        if self.sudah_selesai:
            raise ValueError("Tugas sudah diselesaikan sebelumnya.")
        if not catatan or not str(catatan).strip():
            raise ValueError("Catatan penyelesaian tidak boleh kosong.")
        self._catatan_penyelesaian = str(catatan).strip()
        self._tanggal_selesai = datetime.now()
