from contextlib import closing

from app.models.fasilitas import Fasilitas
from app.repositories.repositori import Repositori

class FasilitasRepositori(Repositori):
    def __init__(self, buat_koneksi):
        self._buat_koneksi = buat_koneksi

    @staticmethod
    def _bangun(b):
        return Fasilitas(b["nama"], b["lokasi"], b["kondisi"],
                         id_fasilitas=b["id"], aktif=bool(b["aktif"]))

    def simpan(self, fasilitas):
        with closing(self._buat_koneksi()) as k, k:
            if fasilitas.id_fasilitas is None:
                kursor = k.execute(
                    "INSERT INTO facilities (nama, lokasi, kondisi, aktif) VALUES (?,?,?,?)",
                    (fasilitas.nama, fasilitas.lokasi, fasilitas.kondisi, int(fasilitas.aktif)))
                fasilitas.id_fasilitas = kursor.lastrowid
            else:
                k.execute("UPDATE facilities SET nama=?, lokasi=?, kondisi=?, aktif=? WHERE id=?",
                          (fasilitas.nama, fasilitas.lokasi, fasilitas.kondisi,
                           int(fasilitas.aktif), fasilitas.id_fasilitas))
        return fasilitas

    def ambil_semua(self):
        with closing(self._buat_koneksi()) as k:
            return [self._bangun(b) for b in k.execute("SELECT * FROM facilities ORDER BY id")]

    def ambil_berdasarkan_id(self, id_fasilitas):
        with closing(self._buat_koneksi()) as k:
            b = k.execute("SELECT * FROM facilities WHERE id=?", (id_fasilitas,)).fetchone()
        return self._bangun(b) if b else None
