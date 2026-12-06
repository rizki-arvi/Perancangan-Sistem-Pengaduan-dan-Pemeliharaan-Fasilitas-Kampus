"""Mengisi database dengan data contoh untuk demo/presentasi.

Jalankan SEKALI pada database kosong:
    python isi_data_demo.py
Semua data dibuat lewat layanan (bukan SQL langsung), sehingga aturan bisnis
dan alur status tetap berlaku.
"""
from app import create_app

app = create_app()
akun = app.extensions["layanan_akun"]
fasilitas_svc = app.extensions["layanan_fasilitas"]
pengaduan_svc = app.extensions["layanan_pengaduan"]
repo_pengguna = app.extensions["pengguna_repositori"]

if repo_pengguna.cari_berdasarkan_email("asti@kampus.test"):
    raise SystemExit("Data demo sudah pernah diisi. Hapus instance/pengaduan.db untuk mengulang.")

admin = repo_pengguna.cari_berdasarkan_email("admin@kampus.test")
teknisi = repo_pengguna.cari_berdasarkan_email("teknisi@kampus.test")
teknisi2 = akun.buat_akun_teknisi(admin, "Rudi Hartono", "rudi@kampus.test", "teknisi123")

asti = akun.registrasi_pelapor("Asti Oktapianti", "asti@kampus.test", "pelapor123")
viana = akun.registrasi_pelapor("Viana Nurlita", "viana@kampus.test", "pelapor123")

f = {x.nama: x for x in fasilitas_svc.daftar_fasilitas()}
for nama, lokasi, kondisi in [
    ("Lampu Koridor Lt. 2", "Gedung A Lt. 2", "Rusak"),
    ("AC Ruang 304", "Gedung C Lt. 3", "Kurang baik"),
    ("Wi-Fi Perpustakaan", "Perpustakaan Pusat", "Kurang baik"),
    ("Kursi Ruang 305", "Gedung C Lt. 3", "Rusak"),
]:
    f[nama] = fasilitas_svc.tambah_fasilitas(admin, nama, lokasi, kondisi)


def ajukan(pelapor, fasilitas, kategori, isi):
    return pengaduan_svc.buat_pengaduan(pelapor, f[fasilitas].id_fasilitas, kategori, isi)


# 1) Selesai
p = ajukan(asti, "Lampu Koridor Lt. 2", "Listrik", "Dua lampu koridor dekat tangga padam sejak Senin malam.")
pengaduan_svc.verifikasi(admin, p.id_pengaduan)
pengaduan_svc.tugaskan(admin, p.id_pengaduan, teknisi.id_pengguna)
pengaduan_svc.mulai_perbaikan(teknisi, p.id_pengaduan)
pengaduan_svc.tambah_catatan(teknisi, p.id_pengaduan, "Ballast lampu rusak, penggantian sedang disiapkan.")
pengaduan_svc.selesaikan(teknisi, p.id_pengaduan, "Ballast dan dua tabung lampu diganti, koridor kembali terang.")

# 2) Dalam perbaikan
p = ajukan(asti, "AC Ruang 304", "Listrik", "AC tidak dingin dan mengeluarkan bunyi keras saat kuliah siang.")
pengaduan_svc.verifikasi(admin, p.id_pengaduan)
pengaduan_svc.tugaskan(admin, p.id_pengaduan, teknisi.id_pengguna)
pengaduan_svc.mulai_perbaikan(teknisi, p.id_pengaduan)
pengaduan_svc.tambah_catatan(teknisi, p.id_pengaduan, "Freon habis, menunggu pengisian ulang.")

# 3) Ditugaskan
p = ajukan(viana, "Wi-Fi Perpustakaan", "Jaringan", "Wi-Fi di ruang baca lantai 2 sering terputus setiap 10 menit.")
pengaduan_svc.verifikasi(admin, p.id_pengaduan)
pengaduan_svc.tugaskan(admin, p.id_pengaduan, teknisi2.id_pengguna)

# 4) Diverifikasi
p = ajukan(viana, "Toilet Lantai 1", "Sanitasi", "Keran wastafel bocor dan lantai toilet selalu tergenang.")
pengaduan_svc.verifikasi(admin, p.id_pengaduan)

# 5) Ditolak
p = ajukan(asti, "Proyektor Lab 2", "Jaringan", "Proyektor tidak bisa dipakai.")
pengaduan_svc.tolak(admin, p.id_pengaduan, "Proyektor sedang dipinjam unit lain, bukan rusak.")

# 6) Diajukan
ajukan(viana, "Kursi Ruang 305", "Furnitur", "Tiga kursi di baris belakang patah kakinya dan berbahaya diduduki.")

print("Data demo berhasil diisi.")
print("Pelapor : asti@kampus.test / pelapor123, viana@kampus.test / pelapor123")
print("Admin   : admin@kampus.test / admin123")
print("Teknisi : teknisi@kampus.test / teknisi123, rudi@kampus.test / teknisi123")
