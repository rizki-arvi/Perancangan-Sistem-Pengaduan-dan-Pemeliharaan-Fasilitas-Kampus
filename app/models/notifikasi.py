"""Model Notifikasi."""

from datetime import datetime


class Notifikasi:
    """Satu pesan notifikasi untuk satu pengguna."""

    def __init__(
        self, penerima, pesan, id_notifikasi=None, waktu=None, sudah_dibaca=False
    ):
        if penerima is None:
            raise ValueError("Notifikasi harus memiliki penerima.")
        if not pesan or not str(pesan).strip():
            raise ValueError("Pesan notifikasi tidak boleh kosong.")
        self.id_notifikasi = id_notifikasi
        self._penerima = penerima
        self._pesan = str(pesan).strip()
        self._waktu = waktu or datetime.now()
        self._sudah_dibaca = bool(sudah_dibaca)

    @property
    def penerima(self):
        return self._penerima

    @property
    def pesan(self):
        return self._pesan

    @property
    def waktu(self):
        return self._waktu

    @property
    def sudah_dibaca(self):
        return self._sudah_dibaca

    def tandai_dibaca(self, oleh):
        """Hanya penerima yang boleh menandai dibaca (dibandingkan lewat id)."""
        sama = oleh is self._penerima or (
            oleh is not None
            and oleh.id_pengguna is not None
            and oleh.id_pengguna == self._penerima.id_pengguna
        )
        if not sama:
            raise PermissionError(
                "Hanya penerima yang dapat menandai notifikasi dibaca."
            )
        self._sudah_dibaca = True
