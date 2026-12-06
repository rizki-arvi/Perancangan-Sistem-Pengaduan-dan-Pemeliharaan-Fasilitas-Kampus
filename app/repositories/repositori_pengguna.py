from contextlib import closing

from app.models.pengguna import Admin, Pelapor, Teknisi
from app.repositories.repositori import PencariEmail, Repositori

# Peran baru cukup menambah entri (OCP), tanpa if-else.
_PETA_PERAN = {"Pelapor": Pelapor, "Admin": Admin, "Teknisi": Teknisi}


class PenggunaRepositori(Repositori, PencariEmail):
    def __init__(self, buat_koneksi):
        self._buat_koneksi = buat_koneksi

    def _bangun(self, baris):
        kelas = _PETA_PERAN[baris["peran"]]
        return kelas(
            baris["nama"],
            baris["email"],
            id_pengguna=baris["id"],
            aktif=bool(baris["aktif"]),
            password_hash=baris["password_hash"],
        )

    def simpan(self, pengguna):
        with closing(self._buat_koneksi()) as k, k:
            if pengguna.id_pengguna is None:
                kursor = k.execute(
                    "INSERT INTO users (nama, email, password_hash, peran, aktif) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        pengguna.nama,
                        pengguna.email,
                        pengguna.password_hash,
                        pengguna.peran,
                        int(pengguna.aktif),
                    ),
                )
                pengguna.id_pengguna = kursor.lastrowid
            else:
                k.execute(
                    "UPDATE users SET nama=?, email=?, password_hash=?, aktif=? WHERE id=?",
                    (
                        pengguna.nama,
                        pengguna.email,
                        pengguna.password_hash,
                        int(pengguna.aktif),
                        pengguna.id_pengguna,
                    ),
                )
        return pengguna

    def ambil_semua(self):
        with closing(self._buat_koneksi()) as k:
            return [
                self._bangun(b) for b in k.execute("SELECT * FROM users ORDER BY id")
            ]

    def ambil_berdasarkan_id(self, id_pengguna):
        with closing(self._buat_koneksi()) as k:
            baris = k.execute(
                "SELECT * FROM users WHERE id=?", (id_pengguna,)
            ).fetchone()
        return self._bangun(baris) if baris else None

    def cari_berdasarkan_email(self, email):
        with closing(self._buat_koneksi()) as k:
            baris = k.execute(
                "SELECT * FROM users WHERE email=?", ((email or "").strip().lower(),)
            ).fetchone()
        return self._bangun(baris) if baris else None
