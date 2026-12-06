"""Repositori in-memory untuk pengujian layanan tanpa SQLite.

Bukti DIP (M1 Bab 8.5 poin 5): layanan hanya bergantung pada abstraksi
Repositori, sehingga implementasi penyimpanan dapat diganti dengan kelas
di berkas ini tanpa mengubah logika bisnis.
"""

from app.repositories.repositori import PencariEmail, Repositori


class RepositoriMemori(Repositori):
    """Menyimpan objek dalam dict dan memberi id integer otomatis.

    atribut_id adalah nama atribut id pada model yang disimpan,
    misalnya "id_fasilitas", "id_pengaduan", atau "id_notifikasi".
    """

    def __init__(self, atribut_id):
        self._atribut_id = atribut_id
        self._data = {}
        self._id_berikutnya = 1

    def simpan(self, objek):
        """INSERT bila id None (id diberikan), UPDATE bila id sudah ada."""
        id_objek = getattr(objek, self._atribut_id)
        if id_objek is None:
            id_objek = self._id_berikutnya
            self._id_berikutnya += 1
            setattr(objek, self._atribut_id, id_objek)
        self._data[id_objek] = objek
        return objek

    def ambil_semua(self):
        return list(self._data.values())

    def ambil_berdasarkan_id(self, id_objek):
        return self._data.get(id_objek)


class PenggunaRepositoriMemori(RepositoriMemori, PencariEmail):
    """Repositori pengguna dengan method khusus cari_berdasarkan_email."""

    def __init__(self):
        super().__init__("id_pengguna")

    def cari_berdasarkan_email(self, email):
        for pengguna in self._data.values():
            if pengguna.email == email:
                return pengguna
        return None
