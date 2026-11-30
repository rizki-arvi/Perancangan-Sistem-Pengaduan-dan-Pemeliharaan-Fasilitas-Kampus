"""Model Fasilitas kampus."""

class Fasilitas:
    def __init__(self, nama, lokasi, kondisi, id_fasilitas=None, aktif=True):
        self._id_fasilitas = id_fasilitas
        self._nama = self._wajib(nama, "Nama")
        self._lokasi = self._wajib(lokasi, "Lokasi")
        self._kondisi = self._wajib(kondisi, "Kondisi")
        self._aktif = bool(aktif)

    @staticmethod
    def _wajib(nilai, label):
        nilai = (nilai or "").strip()
        if not nilai:
            raise ValueError(f"{label} fasilitas tidak boleh kosong.")
        return nilai

    @property
    def id_fasilitas(self):
        return self._id_fasilitas

    @id_fasilitas.setter
    def id_fasilitas(self, nilai):
        if self._id_fasilitas is not None and self._id_fasilitas != nilai:
            raise ValueError("Id fasilitas tidak boleh diubah.")
        self._id_fasilitas = nilai

    nama = property(lambda self: self._nama)
    lokasi = property(lambda self: self._lokasi)
    kondisi = property(lambda self: self._kondisi)
    aktif = property(lambda self: self._aktif)

    def ubah_data(self, nama, lokasi, kondisi):
        n = self._wajib(nama, "Nama")
        l = self._wajib(lokasi, "Lokasi")
        k = self._wajib(kondisi, "Kondisi")
        self._nama, self._lokasi, self._kondisi = n, l, k

    def nonaktifkan(self):
        """Fasilitas tidak dihapus agar pengaduan lama tetap utuh (BR14)."""
        self._aktif = False
