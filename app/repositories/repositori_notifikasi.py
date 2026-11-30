from contextlib import closing
from datetime import datetime

from app.models.notifikasi import Notifikasi
from app.repositories.repositori import Repositori


class NotifikasiRepositori(Repositori):
    """Penyaringan per penerima dilakukan layanan (Bab 7.3b)."""

    def __init__(self, buat_koneksi, pengguna_repositori):
        self._buat_koneksi = buat_koneksi
        self._pengguna = pengguna_repositori

    def _bangun(self, b):
        return Notifikasi(self._pengguna.ambil_berdasarkan_id(b["penerima_id"]), b["pesan"],
                          id_notifikasi=b["id"], waktu=datetime.fromisoformat(b["waktu"]),
                          sudah_dibaca=bool(b["sudah_dibaca"]))

    def simpan(self, notifikasi):
        with closing(self._buat_koneksi()) as k, k:
            if notifikasi.id_notifikasi is None:
                kursor = k.execute(
                    "INSERT INTO notifications (penerima_id, pesan, waktu, sudah_dibaca) "
                    "VALUES (?,?,?,?)",
                    (notifikasi.penerima.id_pengguna, notifikasi.pesan,
                     notifikasi.waktu.isoformat(), int(notifikasi.sudah_dibaca)))
                notifikasi.id_notifikasi = kursor.lastrowid
            else:
                k.execute("UPDATE notifications SET sudah_dibaca=? WHERE id=?",
                          (int(notifikasi.sudah_dibaca), notifikasi.id_notifikasi))
        return notifikasi

    def ambil_semua(self):
        with closing(self._buat_koneksi()) as k:
            baris = k.execute("SELECT * FROM notifications ORDER BY id").fetchall()
        return [self._bangun(b) for b in baris]

    def ambil_berdasarkan_id(self, id_notifikasi):
        with closing(self._buat_koneksi()) as k:
            b = k.execute("SELECT * FROM notifications WHERE id=?", (id_notifikasi,)).fetchone()
        return self._bangun(b) if b else None
