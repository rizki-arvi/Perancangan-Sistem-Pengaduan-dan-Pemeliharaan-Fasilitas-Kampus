"""Repositori pengaduan: menyimpan pengaduan, riwayat status, tugas, dan catatan progres.

Tidak berisi logika bisnis; riwayat dan catatan bersifat append-only.
"""

from contextlib import closing
from datetime import datetime

from app.models.kategori import ambil_kategori
from app.models.pengaduan import Pengaduan, RiwayatStatus, StatusPengaduan
from app.models.tugas import TugasPemeliharaan
from app.repositories.repositori import Repositori


def _waktu(teks):
    return datetime.fromisoformat(teks) if teks else None


def _iso(waktu):
    return waktu.isoformat() if waktu else None


class PengaduanRepositori(Repositori):

    def __init__(self, buat_koneksi, pengguna_repositori, fasilitas_repositori):
        self._buat_koneksi = buat_koneksi
        self._pengguna = pengguna_repositori
        self._fasilitas = fasilitas_repositori

    # ---------- SIMPAN ----------

    def simpan(self, pengaduan):
        with closing(self._buat_koneksi()) as k, k:

            if pengaduan.id_pengaduan is None:
                kursor = k.execute(
                    """
                    INSERT INTO complaints
                    (pelapor_id, fasilitas_id, kategori, deskripsi,
                     status, alasan_penolakan, tanggal_lapor)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        pengaduan.pelapor.id_pengguna,
                        pengaduan.fasilitas.id_fasilitas,
                        pengaduan.kategori.nama,
                        pengaduan.deskripsi,
                        pengaduan.status.value,
                        pengaduan.alasan_penolakan,
                        _iso(pengaduan.tanggal_lapor)
                    )
                )

                pengaduan.id_pengaduan = kursor.lastrowid

            else:
                k.execute(
                    """
                    UPDATE complaints
                    SET status=?, alasan_penolakan=?
                    WHERE id=?
                    """,
                    (
                        pengaduan.status.value,
                        pengaduan.alasan_penolakan,
                        pengaduan.id_pengaduan
                    )
                )

            self._simpan_riwayat(k, pengaduan)

            if pengaduan.tugas is not None:
                self._simpan_tugas(k, pengaduan)

        return pengaduan

    # ---------- SIMPAN RIWAYAT STATUS ----------

    def _simpan_riwayat(self, k, pengaduan):

        tersimpan = k.execute(
            "SELECT COUNT(*) FROM status_history WHERE complaint_id=?",
            (pengaduan.id_pengaduan,)
        ).fetchone()[0]

        for r in pengaduan.riwayat[tersimpan:]:

            k.execute(
                """
                INSERT INTO status_history
                (complaint_id, status_lama, status_baru,
                 diubah_oleh, waktu, keterangan)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    pengaduan.id_pengaduan,
                    r.status_lama.value if r.status_lama else None,
                    r.status_baru.value,
                    r.diubah_oleh.id_pengguna,
                    _iso(r.waktu),
                    r.keterangan
                )
            )

    # ---------- SIMPAN TUGAS DAN CATATAN PROGRES ----------

    def _simpan_tugas(self, k, pengaduan):

        tugas = pengaduan.tugas

        if tugas.id_tugas is None:

            kursor = k.execute(
                """
                INSERT INTO maintenance_tasks
                (complaint_id, teknisi_id, tanggal_penugasan,
                 tanggal_mulai, tanggal_selesai, catatan_penyelesaian)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    pengaduan.id_pengaduan,
                    tugas.teknisi.id_pengguna,
                    _iso(tugas.tanggal_penugasan),
                    _iso(tugas.tanggal_mulai),
                    _iso(tugas.tanggal_selesai),
                    tugas.catatan_penyelesaian
                )
            )

            tugas.id_tugas = kursor.lastrowid

        else:

            k.execute(
                """
                UPDATE maintenance_tasks
                SET tanggal_mulai=?,
                    tanggal_selesai=?,
                    catatan_penyelesaian=?
                WHERE id=?
                """,
                (
                    _iso(tugas.tanggal_mulai),
                    _iso(tugas.tanggal_selesai),
                    tugas.catatan_penyelesaian,
                    tugas.id_tugas
                )
            )

        tersimpan = k.execute(
            "SELECT COUNT(*) FROM progress_notes WHERE task_id=?",
            (tugas.id_tugas,)
        ).fetchone()[0]

        for catatan in tugas.catatan_progres[tersimpan:]:

            if isinstance(catatan, tuple):
                waktu, isi = catatan
            else:
                waktu = datetime.now()
                isi = catatan

            k.execute(
                """
                INSERT INTO progress_notes (task_id, isi, waktu)
                VALUES (?, ?, ?)
                """,
                (
                    tugas.id_tugas,
                    isi,
                    _iso(waktu)
                )
            )

    # ---------- AMBIL SEMUA PENGADUAN ----------

    def ambil_semua(self):

        with closing(self._buat_koneksi()) as k:

            ids = [
                b["id"]
                for b in k.execute(
                    "SELECT id FROM complaints ORDER BY id"
                )
            ]

        return [
            self.ambil_berdasarkan_id(i)
            for i in ids
        ]

    # ---------- AMBIL PENGADUAN BERDASARKAN ID ----------

    def ambil_berdasarkan_id(self, id_pengaduan):

        with closing(self._buat_koneksi()) as k:

            b = k.execute(
                "SELECT * FROM complaints WHERE id=?",
                (id_pengaduan,)
            ).fetchone()

            if b is None:
                return None

            riwayat_baris = k.execute(
                """
                SELECT * FROM status_history
                WHERE complaint_id=?
                ORDER BY id
                """,
                (id_pengaduan,)
            ).fetchall()

            tugas_baris = k.execute(
                """
                SELECT * FROM maintenance_tasks
                WHERE complaint_id=?
                """,
                (id_pengaduan,)
            ).fetchone()

            catatan = (
                k.execute(
                    """
                    SELECT * FROM progress_notes
                    WHERE task_id=?
                    ORDER BY id
                    """,
                    (tugas_baris["id"],)
                ).fetchall()
                if tugas_baris else []
            )

        # Membentuk kembali riwayat status

        riwayat = [
            RiwayatStatus(
                StatusPengaduan(r["status_lama"])
                if r["status_lama"] else None,

                StatusPengaduan(r["status_baru"]),

                self._pengguna.ambil_berdasarkan_id(
                    r["diubah_oleh"]
                ),

                r["keterangan"],
                _waktu(r["waktu"])
            )
            for r in riwayat_baris
        ]

        # Membentuk kembali objek pengaduan

        pengaduan = Pengaduan(
            self._pengguna.ambil_berdasarkan_id(b["pelapor_id"]),

            self._fasilitas.ambil_berdasarkan_id(
                b["fasilitas_id"]
            ),

            ambil_kategori(b["kategori"]),
            b["deskripsi"],

            id_pengaduan=b["id"],

            status=StatusPengaduan(b["status"]),

            alasan_penolakan=b["alasan_penolakan"],

            tanggal_lapor=_waktu(b["tanggal_lapor"]),

            riwayat=riwayat
        )

        # Membentuk kembali tugas teknisi

        if tugas_baris:

            pengaduan.pasang_tugas(
                TugasPemeliharaan(
                    pengaduan,

                    self._pengguna.ambil_berdasarkan_id(
                        tugas_baris["teknisi_id"]
                    ),

                    id_tugas=tugas_baris["id"],

                    tanggal_penugasan=_waktu(
                        tugas_baris["tanggal_penugasan"]
                    ),

                    tanggal_mulai=_waktu(
                        tugas_baris["tanggal_mulai"]
                    ),

                    tanggal_selesai=_waktu(
                        tugas_baris["tanggal_selesai"]
                    ),

                    catatan_penyelesaian=tugas_baris[
                        "catatan_penyelesaian"
                    ],

                    catatan_progres=[
                        (_waktu(c["waktu"]), c["isi"])
                        for c in catatan
                    ]
                )
            )

        return pengaduan