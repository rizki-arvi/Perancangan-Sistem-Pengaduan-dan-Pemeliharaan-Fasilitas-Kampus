from app.models.galat import AksesDitolak


class KebijakanAkses:
    @staticmethod
    def ditugaskan_kepada(pengaduan, teknisi):
        tugas = pengaduan.tugas
        return tugas is not None and tugas.teknisi.id_pengguna == teknisi.id_pengguna

    def penyaring(self, pengguna):
        if pengguna is None:
            raise AksesDitolak("Anda harus login terlebih dahulu.")
        aturan = {
            "Admin": lambda p: True,
            "Pelapor": lambda p: p.pelapor.id_pengguna == pengguna.id_pengguna,
            "Teknisi": lambda p: self.ditugaskan_kepada(p, pengguna),
        }
        if pengguna.peran not in aturan:
            raise AksesDitolak("Peran pengguna tidak dikenal.")
        return aturan[pengguna.peran]
