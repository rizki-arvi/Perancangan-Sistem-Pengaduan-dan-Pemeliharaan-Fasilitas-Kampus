from app.models.galat import AksesDitolak
from app.models.pengaduan import StatusPengaduan
from app.services.kebijakan_akses import KebijakanAkses

_STATUS_PROSES = {
    StatusPengaduan.DIAJUKAN,
    StatusPengaduan.DIVERIFIKASI,
    StatusPengaduan.DITUGASKAN,
    StatusPengaduan.DALAM_PERBAIKAN,
}


class LayananLaporan:
    def __init__(self, pengaduan_repositori, fasilitas_repositori, akses=None):
        """pengaduan_repositori dan fasilitas_repositori: cukup RepositoriBaca."""
        self._pengaduan_repositori = pengaduan_repositori
        self._fasilitas_repositori = fasilitas_repositori
        self._akses = akses or KebijakanAkses()

    def _milik(self, pengguna):
        boleh = self._akses.penyaring(pengguna)
        return [p for p in self._pengaduan_repositori.ambil_semua() if boleh(p)]

    def statistik(self, pengguna):
        """Jumlah pengaduan yang boleh dilihat pengguna.

        masuk  = semua pengaduan; selesai = status Selesai;
        proses = belum Selesai dan tidak Ditolak; ditolak = status Ditolak.
        """
        daftar = self._milik(pengguna)
        return {
            "masuk": len(daftar),
            "selesai": sum(p.status is StatusPengaduan.SELESAI for p in daftar),
            "proses": sum(p.status in _STATUS_PROSES for p in daftar),
            "ditolak": sum(p.status is StatusPengaduan.DITOLAK for p in daftar),
        }

    def terbaru(self, pengguna, jumlah=3):
        daftar = sorted(
            self._milik(pengguna),
            key=lambda p: (p.tanggal_lapor, p.id_pengaduan or 0),
            reverse=True,
        )
        return daftar[:jumlah]

    def cari(self, pengguna, kata_kunci):
        """Cari pengaduan (sesuai hak akses) dan fasilitas aktif berdasarkan kata kunci."""
        kata = (kata_kunci or "").strip().lower()
        if len(kata) < 2:
            raise ValueError("Kata kunci pencarian minimal 2 karakter.")

        def cocok(*teks):
            return any(kata in (t or "").lower() for t in teks)

        pengaduan = [
            p
            for p in self._milik(pengguna)
            if cocok(p.fasilitas.nama, p.fasilitas.lokasi, p.kategori.nama,
                     p.deskripsi, p.status.value)
        ]
        fasilitas = [
            f
            for f in self._fasilitas_repositori.ambil_semua()
            if f.aktif and cocok(f.nama, f.lokasi, f.kondisi)
        ]
        return {"pengaduan": pengaduan, "fasilitas": fasilitas}

    def riwayat_pemeliharaan(self, admin, status=None):
        """Semua pengaduan yang sudah memiliki tugas pemeliharaan (khusus Admin)."""
        if admin is None or admin.peran != "Admin":
            raise AksesDitolak("Hanya Admin yang dapat melihat riwayat pemeliharaan.")
        hasil = [p for p in self._pengaduan_repositori.ambil_semua() if p.tugas is not None]
        if status is not None:
            hasil = [p for p in hasil if p.status == status]
        hasil.sort(key=lambda p: p.tugas.tanggal_penugasan, reverse=True)
        return hasil
