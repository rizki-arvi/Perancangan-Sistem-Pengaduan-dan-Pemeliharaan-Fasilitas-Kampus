class GalatDomain(Exception):
    """Penanda umum untuk semua galat aturan bisnis sistem pengaduan."""


class TransisiStatusTidakValid(GalatDomain, ValueError):
    """Dilempar saat status pengaduan diubah di luar alur yang diizinkan."""

    def __init__(self, status_lama, status_baru):
        self.status_lama = status_lama
        self.status_baru = status_baru
        super().__init__(
            f"Perubahan status dari {status_lama.value} ke "
            f"{status_baru.value} tidak valid dan tidak sesuai alur."
        )


class AksesDitolak(GalatDomain, PermissionError):
    """Dilempar saat pengguna melakukan tindakan di luar hak perannya."""
