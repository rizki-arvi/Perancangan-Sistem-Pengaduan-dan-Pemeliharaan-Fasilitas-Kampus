from app.models.kategori import Prioritas, ambil_kategori
from app.models.notifikasi import Notifikasi
from app.models.pengaduan import Pengaduan, StatusPengaduan
from app.models.tugas import TugasPemeliharaan

_URUTAN_PRIORITAS = {Prioritas.TINGGI: 0, Prioritas.SEDANG: 1, Prioritas.RENDAH: 2}


class LayananPengaduan:
    def __init__(
        self,
        pengaduan_repositori,
        fasilitas_repositori,
        pengguna_repositori,
        notifikasi_repositori,
    ):
        self._pengaduan_repositori = pengaduan_repositori
        self._fasilitas_repositori = fasilitas_repositori
        self._pengguna_repositori = pengguna_repositori
        self._notifikasi_repositori = notifikasi_repositori

    # ------------------------------------------------------------------
    # Pemeriksaan dan helper privat
    # ------------------------------------------------------------------
    @staticmethod
    def _wajib_admin(oleh):
        if oleh is None or oleh.peran != "Admin":
            raise PermissionError("Hanya Admin yang dapat melakukan tindakan ini.")

    @staticmethod
    def _ditugaskan_kepada(pengaduan, teknisi):
        tugas = pengaduan.tugas
        return tugas is not None and tugas.teknisi.id_pengguna == teknisi.id_pengguna

    def _wajib_teknisi_penanggung(self, teknisi, pengaduan):
        """Memastikan teknisi adalah yang ditugaskan (BR10); mengembalikan tugasnya."""
        if teknisi is None or teknisi.peran != "Teknisi":
            raise PermissionError("Hanya Teknisi yang dapat melakukan tindakan ini.")
        if not self._ditugaskan_kepada(pengaduan, teknisi):
            raise PermissionError("Tugas ini tidak ditugaskan kepada Anda.")
        return pengaduan.tugas

    def _penyaring(self, pengguna):
        """Fungsi penentu pengaduan yang boleh dilihat, dipilih lewat peran (polimorfisme)."""
        if pengguna is None:
            raise PermissionError("Anda harus login terlebih dahulu.")
        penyaring = {
            "Admin": lambda p: True,
            "Pelapor": lambda p: p.pelapor.id_pengguna == pengguna.id_pengguna,
            "Teknisi": lambda p: self._ditugaskan_kepada(p, pengguna),
        }
        if pengguna.peran not in penyaring:
            raise PermissionError("Peran pengguna tidak dikenal.")
        return penyaring[pengguna.peran]

    def _ambil_atau_galat(self, id_pengaduan):
        pengaduan = self._pengaduan_repositori.ambil_berdasarkan_id(id_pengaduan)
        if pengaduan is None:
            raise ValueError("Pengaduan tidak ditemukan.")
        return pengaduan

    def _beritahu_pelapor(self, pengaduan, pesan):
        notifikasi = Notifikasi(pengaduan.pelapor, pesan)
        self._notifikasi_repositori.simpan(notifikasi)

    def _ubah_status_dan_beritahu(
        self, pengaduan, status_baru, oleh, pesan, keterangan="", sebelum_simpan=None
    ):

        pengaduan.ubah_status(status_baru, oleh, keterangan)
        if sebelum_simpan is not None:
            sebelum_simpan(pengaduan)
        self._pengaduan_repositori.simpan(pengaduan)
        self._beritahu_pelapor(pengaduan, pesan)
        return pengaduan

    # ------------------------------------------------------------------
    # Pengajuan dan daftar (F06, F07, F12)
    # ------------------------------------------------------------------
    def buat_pengaduan(self, pelapor, id_fasilitas, nama_kategori, deskripsi):
        if pelapor is None or pelapor.peran != "Pelapor":
            raise PermissionError("Hanya Pelapor yang dapat mengajukan pengaduan.")
        fasilitas = self._fasilitas_repositori.ambil_berdasarkan_id(id_fasilitas)
        if fasilitas is None:
            raise ValueError("Fasilitas tidak ditemukan.")
        kategori = ambil_kategori(nama_kategori)  # ValueError bila tidak terdaftar
        pengaduan = Pengaduan.ajukan(pelapor, fasilitas, kategori, deskripsi)
        self._pengaduan_repositori.simpan(pengaduan)
        self._beritahu_pelapor(pengaduan, "Pengaduan berhasil diajukan.")
        return pengaduan

    def daftar_pengaduan(self, pengguna, status=None):
        """Admin: semua, terurut prioritas (Tinggi-Sedang-Rendah) lalu tanggal.
        Pelapor: miliknya. Teknisi: yang ditugaskan kepadanya."""
        boleh_dilihat = self._penyaring(pengguna)
        hasil = [
            p for p in self._pengaduan_repositori.ambil_semua() if boleh_dilihat(p)
        ]
        if status is not None:
            hasil = [p for p in hasil if p.status == status]
        if pengguna.peran == "Admin":
            hasil.sort(key=lambda p: (_URUTAN_PRIORITAS[p.prioritas], p.tanggal_lapor))
        return hasil

    def ambil_pengaduan(self, pengguna, id_pengaduan):
        """Mengambil satu pengaduan dengan pemeriksaan hak akses (BR10, SK18)."""
        boleh_dilihat = self._penyaring(pengguna)
        pengaduan = self._ambil_atau_galat(id_pengaduan)
        if not boleh_dilihat(pengaduan):
            raise PermissionError("Anda tidak berhak mengakses pengaduan ini.")
        return pengaduan

    # ------------------------------------------------------------------
    # Tindakan Admin (F07, F09)
    # ------------------------------------------------------------------
    def verifikasi(self, admin, id_pengaduan):
        self._wajib_admin(admin)
        pengaduan = self._ambil_atau_galat(id_pengaduan)
        return self._ubah_status_dan_beritahu(
            pengaduan,
            StatusPengaduan.DIVERIFIKASI,
            admin,
            "Pengaduan telah diverifikasi Admin.",
        )

    def tolak(self, admin, id_pengaduan, alasan):
        self._wajib_admin(admin)
        alasan = (alasan or "").strip()
        if not alasan:
            raise ValueError("Alasan penolakan wajib diisi.")
        pengaduan = self._ambil_atau_galat(id_pengaduan)
        return self._ubah_status_dan_beritahu(
            pengaduan,
            StatusPengaduan.DITOLAK,
            admin,
            f"Pengaduan ditolak. Alasan: {alasan}",
            keterangan=alasan,
        )

    def tugaskan(self, admin, id_pengaduan, id_teknisi):
        self._wajib_admin(admin)
        pengaduan = self._ambil_atau_galat(id_pengaduan)
        teknisi = self._pengguna_repositori.ambil_berdasarkan_id(id_teknisi)
        if teknisi is None or teknisi.peran != "Teknisi":
            raise ValueError("Teknisi tidak ditemukan.")
        if not teknisi.aktif:  # BR16
            raise ValueError("Teknisi tidak aktif sehingga tidak dapat ditugaskan.")
        if pengaduan.tugas is not None:  # satu pengaduan satu tugas (Bab 7.3b)
            raise ValueError("Pengaduan ini sudah memiliki tugas.")

        def pasang_tugas(p):
            p.pasang_tugas(TugasPemeliharaan(p, teknisi))

        return self._ubah_status_dan_beritahu(
            pengaduan,
            StatusPengaduan.DITUGASKAN,
            admin,
            f"Pengaduan telah ditugaskan kepada teknisi {teknisi.nama}.",
            sebelum_simpan=pasang_tugas,
        )

    # ------------------------------------------------------------------
    # Tindakan Teknisi (F10, F11)
    # ------------------------------------------------------------------
    def mulai_perbaikan(self, teknisi, id_pengaduan):
        pengaduan = self._ambil_atau_galat(id_pengaduan)
        self._wajib_teknisi_penanggung(teknisi, pengaduan)
        return self._ubah_status_dan_beritahu(
            pengaduan,
            StatusPengaduan.DALAM_PERBAIKAN,
            teknisi,
            "Perbaikan sedang dikerjakan.",
            sebelum_simpan=lambda p: p.tugas.mulai(),
        )

    def tambah_catatan(self, teknisi, id_pengaduan, isi):
        """Tidak mengubah status dan tidak membuat notifikasi (Bab 7.5)."""
        pengaduan = self._ambil_atau_galat(id_pengaduan)
        tugas = self._wajib_teknisi_penanggung(teknisi, pengaduan)
        tugas.tambah_catatan((isi or "").strip())
        self._pengaduan_repositori.simpan(pengaduan)
        return pengaduan

    def selesaikan(self, teknisi, id_pengaduan, catatan):
        pengaduan = self._ambil_atau_galat(id_pengaduan)
        tugas = self._wajib_teknisi_penanggung(teknisi, pengaduan)
        if not pengaduan.status.dapat_menjadi(StatusPengaduan.SELESAI):
            raise ValueError(
                "Perbaikan hanya dapat diselesaikan saat status Dalam Perbaikan."
            )
        catatan = (catatan or "").strip()
        # Catatan diperiksa lebih dulu (BR13) agar kegagalan tidak
        # meninggalkan status yang sudah berubah.
        tugas.selesai(catatan)
        return self._ubah_status_dan_beritahu(
            pengaduan,
            StatusPengaduan.SELESAI,
            teknisi,
            f"Perbaikan selesai. Catatan: {catatan}",
        )

    # ------------------------------------------------------------------
    # Notifikasi (F13)
    # ------------------------------------------------------------------
    def daftar_notifikasi(self, pengguna):
        """Notifikasi milik pengguna, terbaru lebih dulu."""
        if pengguna is None:
            raise PermissionError("Anda harus login terlebih dahulu.")
        milik = [
            n
            for n in self._notifikasi_repositori.ambil_semua()
            if n.penerima.id_pengguna == pengguna.id_pengguna
        ]
        milik.sort(key=lambda n: (n.waktu, n.id_notifikasi), reverse=True)
        return milik

    def tandai_dibaca(self, pengguna, id_notifikasi):
        notifikasi = self._notifikasi_repositori.ambil_berdasarkan_id(id_notifikasi)
        if notifikasi is None:
            raise ValueError("Notifikasi tidak ditemukan.")
        notifikasi.tandai_dibaca(pengguna)  # PermissionError bila bukan penerima
        return self._notifikasi_repositori.simpan(notifikasi)
