"""LayananFasilitas: pengelolaan data fasilitas oleh Admin.

Rujukan M1: F05, BR14, BR17, Tabel 7.3, SK08.
"""
from app.models.fasilitas import Fasilitas


class LayananFasilitas:
    def __init__(self, fasilitas_repositori):
        self._fasilitas_repositori = fasilitas_repositori

    @staticmethod
    def _wajib_admin(oleh):
        if oleh is None or oleh.peran != "Admin":
            raise PermissionError("Hanya Admin yang dapat mengelola data fasilitas.")

    def _ambil_atau_galat(self, id_fasilitas):
        fasilitas = self._fasilitas_repositori.ambil_berdasarkan_id(id_fasilitas)
        if fasilitas is None:
            raise ValueError("Fasilitas tidak ditemukan.")
        return fasilitas

    def tambah_fasilitas(self, oleh, nama, lokasi, kondisi):
        self._wajib_admin(oleh)
        fasilitas = Fasilitas(nama, lokasi, kondisi)  # validasi oleh model
        return self._fasilitas_repositori.simpan(fasilitas)

    def ubah_fasilitas(self, oleh, id_fasilitas, nama, lokasi, kondisi):
        self._wajib_admin(oleh)
        fasilitas = self._ambil_atau_galat(id_fasilitas)
        fasilitas.ubah_data(nama, lokasi, kondisi)
        return self._fasilitas_repositori.simpan(fasilitas)

    def nonaktifkan_fasilitas(self, oleh, id_fasilitas):
        """Hanya menonaktifkan, tidak menghapus data (BR14)."""
        self._wajib_admin(oleh)
        fasilitas = self._ambil_atau_galat(id_fasilitas)
        fasilitas.nonaktifkan()
        return self._fasilitas_repositori.simpan(fasilitas)

    def daftar_fasilitas(self, hanya_aktif=False):
        semua = self._fasilitas_repositori.ambil_semua()
        if hanya_aktif:
            semua = [f for f in semua if f.aktif]
        return semua
