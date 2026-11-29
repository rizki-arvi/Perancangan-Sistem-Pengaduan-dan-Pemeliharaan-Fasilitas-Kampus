"""Model Fasilitas kampus."""


def _wajib_isi(nilai, nama_field):
    if nilai is None or not str(nilai).strip():
        raise ValueError(f"{nama_field} tidak boleh kosong.")
    return str(nilai).strip()


class Fasilitas:
    """Fasilitas kampus yang dapat dilaporkan kerusakannya (BR14, BR17)."""

    def __init__(self, nama, lokasi, kondisi, id_fasilitas=None, aktif=True):
        self.id_fasilitas = id_fasilitas
        self._nama = _wajib_isi(nama, "Nama fasilitas")
        self._lokasi = _wajib_isi(lokasi, "Lokasi fasilitas")
        self._kondisi = _wajib_isi(kondisi, "Kondisi fasilitas")
        self._aktif = bool(aktif)

    @property
    def nama(self):
        return self._nama

    @property
    def lokasi(self):
        return self._lokasi

    @property
    def kondisi(self):
        return self._kondisi

    @property
    def aktif(self):
        return self._aktif

    def ubah_data(self, nama, lokasi, kondisi):
        # Validasi semua dulu agar tidak ada data yang berubah setengah.
        nama = _wajib_isi(nama, "Nama fasilitas")
        lokasi = _wajib_isi(lokasi, "Lokasi fasilitas")
        kondisi = _wajib_isi(kondisi, "Kondisi fasilitas")
        self._nama, self._lokasi, self._kondisi = nama, lokasi, kondisi

    def nonaktifkan(self):
        """Fasilitas tidak dihapus agar riwayat pengaduan tetap terjaga (BR14)."""
        self._aktif = False

    def __repr__(self):
        return f"<Fasilitas {self._nama}>"
