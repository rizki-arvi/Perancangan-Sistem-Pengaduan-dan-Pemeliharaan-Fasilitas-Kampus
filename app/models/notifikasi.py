"""Kanal notifikasi perubahan status pengaduan."""

from datetime import datetime

from app.models.galat import AksesDitolak


class Notifikasi:
    def __init__(
        self, penerima, pesan, id_notifikasi=None, waktu=None, sudah_dibaca=False
    ):
        pesan = (pesan or "").strip()
        if not pesan:
            raise ValueError("Pesan notifikasi tidak boleh kosong.")
        self._id_notifikasi = id_notifikasi
        self._penerima = penerima
        self._pesan = pesan
        self._waktu = waktu or datetime.now()
        self._sudah_dibaca = bool(sudah_dibaca)

    @property
    def id_notifikasi(self):
        return self._id_notifikasi

    @id_notifikasi.setter
    def id_notifikasi(self, nilai):
        if self._id_notifikasi is not None and self._id_notifikasi != nilai:
            raise ValueError("Id notifikasi tidak boleh diubah.")
        self._id_notifikasi = nilai

    penerima = property(lambda self: self._penerima)
    pesan = property(lambda self: self._pesan)
    waktu = property(lambda self: self._waktu)
    sudah_dibaca = property(lambda self: self._sudah_dibaca)

    def tandai_dibaca(self, oleh):
        if (
            oleh is None
            or oleh.id_pengguna is None
            or oleh.id_pengguna != self._penerima.id_pengguna
        ):
            raise PermissionError(
                "Hanya penerima yang dapat menandai notifikasi dibaca."
            )
        self._sudah_dibaca = True
