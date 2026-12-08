"""Model untuk pengaduan fasilitas publik."""

from datetime import datetime
from enum import Enum

from app.models.galat import TransisiStatusTidakValid
from app.models.kategori import KategoriPengaduan


class StatusPengaduan(Enum):
    DIAJUKAN = "Diajukan"
    DIVERIFIKASI = "Diverifikasi"
    DITOLAK = "Ditolak"
    DITUGASKAN = "Ditugaskan"
    DALAM_PERBAIKAN = "Dalam Perbaikan"
    SELESAI = "Selesai"

    def dapat_menjadi(self, status_baru):
        """True bila perpindahan ke `status_baru` diizinkan (Tabel 7.5b)."""
        return status_baru in _PERPINDAHAN[self]


# Peta perpindahan berupa dict (bukan if-else panjang).
# Ditolak dan Selesai adalah status akhir sehingga tidak punya tujuan.
_PERPINDAHAN = {
    StatusPengaduan.DIAJUKAN: {
        StatusPengaduan.DIVERIFIKASI,
        StatusPengaduan.DITOLAK,
    },
    StatusPengaduan.DIVERIFIKASI: {
        StatusPengaduan.DITUGASKAN,
    },
    StatusPengaduan.DITUGASKAN: {
        StatusPengaduan.DALAM_PERBAIKAN,
    },
    StatusPengaduan.DALAM_PERBAIKAN: {
        StatusPengaduan.SELESAI,
    },
    StatusPengaduan.DITOLAK: set(),
    StatusPengaduan.SELESAI: set(),
}


class RiwayatStatus:
    """Satu catatan perubahan status; tidak diubah setelah dibuat."""

    def __init__(
        self, status_lama, status_baru, diubah_oleh, keterangan="", waktu=None
    ):
        self._status_lama = status_lama
        self._status_baru = status_baru
        self._diubah_oleh = diubah_oleh
        self._keterangan = keterangan or ""
        self._waktu = waktu or datetime.now()

    @property
    def status_lama(self):
        return self._status_lama

    @property
    def status_baru(self):
        return self._status_baru

    @property
    def diubah_oleh(self):
        return self._diubah_oleh

    @property
    def keterangan(self):
        return self._keterangan

    @property
    def waktu(self):
        return self._waktu


class Pengaduan:
    """Satu laporan kerusakan beserta status penanganannya."""

    def __init__(
        self,
        pelapor,
        fasilitas,
        kategori,
        deskripsi,
        id_pengaduan=None,
        status=StatusPengaduan.DIAJUKAN,
        alasan_penolakan="",
        tanggal_lapor=None,
        riwayat=None,
        tugas=None,
    ):
        if pelapor is None:
            raise ValueError("Pengaduan harus memiliki Pelapor.")
        if fasilitas is None:
            raise ValueError("Pengaduan harus memiliki fasilitas.")
        if not isinstance(kategori, KategoriPengaduan):
            raise ValueError("Kategori kerusakan harus dipilih.")
        if not deskripsi or not deskripsi.strip():
            raise ValueError("Deskripsi kerusakan tidak boleh kosong.")

        self.id_pengaduan = id_pengaduan
        self._pelapor = pelapor
        self._fasilitas = fasilitas
        self._kategori = kategori
        self._deskripsi = str(deskripsi).strip()
        self._status = status  # hanya bisa DIBACA dari luar
        self._alasan_penolakan = alasan_penolakan or ""
        self._tanggal_lapor = tanggal_lapor or datetime.now()
        self._riwayat = list(riwayat) if riwayat else []
        self._tugas = tugas

    @classmethod
    def ajukan(cls, pelapor, fasilitas, kategori, deskripsi):
        """Buat pengaduan baru berstatus Diajukan beserta riwayat pertamanya.

        Fasilitas aktif diperiksa di sini, bukan di konstruktor, supaya
        pengaduan lama tetap dapat dimuat walau fasilitasnya sudah
        dinonaktifkan (BR14, BR17).
        """
        if fasilitas is None or not fasilitas.aktif:
            raise ValueError("Fasilitas tidak ditemukan atau sudah nonaktif.")

        pengaduan = cls(pelapor, fasilitas, kategori, deskripsi)

        pengaduan._riwayat.append(
            RiwayatStatus(
                None,
                StatusPengaduan.DIAJUKAN,
                pelapor,
                "Pengaduan diajukan.",
            )
        )

        return pengaduan

    @property
    def pelapor(self):
        return self._pelapor

    @property
    def fasilitas(self):
        return self._fasilitas

    @property
    def kategori(self):
        return self._kategori

    @property
    def deskripsi(self):
        return self._deskripsi

    @property
    def status(
        self,
    ):  # Status hanya bisa diubah lewat ubah_status(), yang memeriksa alur, mewajibkan alasan untuk penolakan, dan mencatat riwayat. Aturan bisnis tidak bisa dilanggar dari luar.
        return self._status

    @property
    def alasan_penolakan(self):
        return self._alasan_penolakan

    @property
    def tanggal_lapor(self):
        return self._tanggal_lapor

    @property
    def prioritas(self):
        return self._kategori.prioritas

    @property
    def target_hari(self):
        return self._kategori.target_hari

    @property
    def riwayat(self):
        """Salinan list agar riwayat asli tidak bisa diubah dari luar."""
        return list(self._riwayat)

    @property
    def tugas(self):
        return self._tugas

    def ubah_status(self, status_baru, oleh, keterangan=""):
        """Ubah status sesuai alur dan catat RiwayatStatus.

        Untuk status Ditolak, `keterangan` wajib diisi dan disimpan sebagai
        alasan penolakan (BR08).
        """
        if not isinstance(status_baru, StatusPengaduan):
            raise ValueError("Status baru tidak valid.")

        if not self._status.dapat_menjadi(status_baru):
            raise TransisiStatusTidakValid(self._status, status_baru)

        keterangan = (keterangan or "").strip()

        if status_baru is StatusPengaduan.DITOLAK:
            if not keterangan:
                raise ValueError("Alasan penolakan wajib diisi.")
            self._alasan_penolakan = keterangan

        status_lama = self._status
        self._status = status_baru

        self._riwayat.append(RiwayatStatus(status_lama, status_baru, oleh, keterangan))

    def pasang_tugas(self, tugas):
        """Hubungkan TugasPemeliharaan; satu pengaduan hanya boleh satu tugas."""
        if self._tugas is not None:
            raise ValueError("Pengaduan ini sudah memiliki tugas pemeliharaan.")

        if tugas.pengaduan is not self:
            raise ValueError("Tugas tersebut milik pengaduan lain.")

        self._tugas = tugas

    def __repr__(self):
        return f"<Pengaduan {self.id_pengaduan} {self._status.value}>"
