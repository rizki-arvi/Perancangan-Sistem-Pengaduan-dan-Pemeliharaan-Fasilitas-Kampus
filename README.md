# Sistem Pengaduan dan Pemeliharaan Fasilitas Kampus Berbasis Python
 
Perancangan dan prototipe aplikasi web untuk mencatat pengaduan kerusakan fasilitas kampus, mulai dari pelaporan hingga penyelesaian perbaikan. Dibangun dengan **Python (Flask)** dan **SQLite** menggunakan pendekatan **Object-Oriented Programming (OOP)** dengan prinsip **SOLID** sebagai pedoman desain.
 
Proyek mata kuliah **Pemrograman Berorientasi Objek (ISP132)**, Program Studi S1 Sistem Informasi, Fakultas Sains dan Teknologi, Universitas Jambi.
 
> **Catatan:** ini adalah prototipe untuk keperluan pembelajaran. Prioritas dan target waktu penanganan adalah asumsi kelompok untuk simulasi, bukan ketentuan resmi Universitas Jambi. Sistem tidak terintegrasi dengan sistem resmi kampus.
 
**Status:** Milestone 3 (Implementasi Final dan Presentasi). Semua backlog Milestone 2 (B01–B06) telah diselesaikan; 129 unit test lulus.
 
---
 
## Anggota Kelompok 5
 
| Nama | NIM | Peran pada Milestone 3 |
|------|-----|------------------------|
| Asti Oktapianti | F1E125072 | B03 exception domain dan ISP, B04 kanal notifikasi (bersama Kayla) |
| Rizki Arvi Passa | F1E125054 | B02 tes repositori SQLite, B05 README dan data demo |
| Kayla Innayah | F1E125074 | B04 kanal notifikasi, B06 tes halaman web, LayananLaporan |
| Viana Nurlita | F1E125018 | Koordinator, B01 halaman Admin, B05 tampilan baru |
 
**Dosen Pengampu:** Edi Saputra, S.T., M.Sc.; Pariyadi, S.Kom., M.Kom.; Hamzah Alghifari, S.Kom., M.Kom.; Muhammad Damas Fatih, S.Kom., M.Kom.
 
---
 
## Deskripsi Singkat
 
Laporan kerusakan fasilitas sering disampaikan lewat komunikasi langsung atau pesan sehingga perkembangan penanganannya tidak terdokumentasi di satu tempat. Sistem ini mengatur alurnya: pelapor mengajukan pengaduan, admin memverifikasi dan menugaskan teknisi, teknisi memperbarui progres sampai selesai, dan pelapor dapat memantau status serta menerima notifikasi.
 
Kerusakan dikelompokkan ke dalam empat kategori. Prioritas dan target waktu ditentukan otomatis dari kategori:
 
| Kategori | Contoh kerusakan | Prioritas | Target waktu |
|----------|------------------|-----------|--------------|
| Listrik | AC, proyektor, lampu, stop kontak | Tinggi | 2 hari |
| Sanitasi | Toilet, keran, saluran air | Tinggi | 2 hari |
| Jaringan | Wi-Fi, kabel jaringan, akses internet | Sedang | 3 hari |
| Furnitur | Meja, kursi, papan tulis | Rendah | 7 hari |
 
## Aktor dan Fitur
 
| Aktor | Kemampuan |
|-------|-----------|
| **Pelapor** | Registrasi mandiri (akun langsung aktif), login/logout, mengajukan pengaduan (fasilitas, kategori, deskripsi), melihat status dan riwayat pengaduan, melihat notifikasi |
| **Admin** | Mengelola data fasilitas dan akun Teknisi, melihat daftar pengaduan terurut prioritas, memverifikasi atau menolak (dengan alasan), menugaskan teknisi aktif, melihat riwayat pemeliharaan |
| **Teknisi** | Melihat tugas yang ditugaskan kepadanya, memulai perbaikan, menambah catatan progres, menyelesaikan perbaikan dengan catatan penyelesaian |
 
Fitur lintas peran: validasi data, pembatasan akses sesuai peran, kata sandi disimpan sebagai hash (PBKDF2 + salt), pencatatan riwayat dan notifikasi pada setiap perubahan status, **pencarian** laporan/fasilitas (sesuai hak akses), **statistik dan riwayat laporan** di sidebar, serta **"Ingat saya"** (sesi login 30 hari).
 
### Alur Status Pengaduan
 
```
Diajukan -> Diverifikasi -> Ditugaskan -> Dalam Perbaikan -> Selesai
Diajukan -> Ditolak   (alasan wajib; status akhir)
```
 
Perubahan di luar alur, atau oleh aktor yang tidak berwenang, ditolak sistem. Catatan progres hanya dapat ditambahkan saat status *Dalam Perbaikan* dan tidak mengubah status.
 
---
 
## Teknologi
 
- Python 3.10 atau lebih baru
- Flask (backend web, Jinja2 templates)
- SQLite (penyimpanan data, modul `sqlite3` bawaan Python)
- HTML, CSS, JavaScript (antarmuka)
- `unittest` (pengujian)
- Pustaka standar untuk hash kata sandi (`hashlib`, `hmac`)
 
Daftar dependensi dengan versi pasti ada di `requirements.txt`.
 
## Arsitektur dan Desain OOP
 
Rancangan terdiri atas **20 elemen** dalam tiga kelompok. Lapisan model tidak mengimpor `flask` maupun `sqlite3`, dan lapisan routes tidak memuat logika bisnis.
 
| Lapisan | Isi | Tanggung jawab |
|---------|-----|----------------|
| **Model** | `Pengguna` (abstrak), `Pelapor`, `Admin`, `Teknisi`, `Fasilitas`, `KategoriPengaduan`, `Pengaduan`, `TugasPemeliharaan`, `RiwayatStatus`, `Notifikasi`; enum `StatusPengaduan` dan `Prioritas` | Data entitas dan aturan yang melekat: peran, validasi, alur status, penyelesaian tugas |
| **Layanan** | `LayananAkun`, `LayananFasilitas`, `LayananPengaduan`, `LayananLaporan` (baca-saja), `KebijakanAkses`, `KanalNotifikasi` (abstrak) + `NotifikasiWeb`, `NotifikasiLog` | Mengoordinasikan proses bisnis, hak akses, dan pengiriman notifikasi |
| **Repositori** | `RepositoriBaca`, `RepositoriTulis`, `Repositori`, `PencariEmail` (kontrak abstrak), `PenggunaRepositori`, `FasilitasRepositori`, `PengaduanRepositori`, `NotifikasiRepositori` | Menyimpan dan mengambil data dari SQLite |
| **Galat domain** | `GalatDomain`, `TransisiStatusTidakValid` (turunan `ValueError`), `AksesDitolak` (turunan `PermissionError`) | Pesan galat aturan bisnis yang spesifik |
 
Alur panggilan: **route** -> **layanan** -> **model** -> **repositori**.
 
### Penerapan Konsep OOP
 
| Konsep | Penerapan |
|--------|-----------|
| Class dan object | Setiap entitas domain adalah class, misalnya `LayananAkun.registrasi_pelapor()` membuat objek `Pelapor` |
| Enkapsulasi | `Pengaduan._status` hanya berubah lewat `ubah_status()`; `Pengguna._password_hash` hanya lewat `atur_password()` |
| Inheritance | `Pengguna` -> `Pelapor`, `Admin`, `Teknisi` |
| Abstraction | `Pengguna(ABC)`, `RepositoriBaca`/`RepositoriTulis`, `KanalNotifikasi(ABC)` |
| Polimorfisme | `daftar_menu()` per peran untuk menu sidebar; `kanal.kirim()` untuk setiap kanal notifikasi; `simpan()` pada repositori SQLite maupun memori |
 
### Penerapan Prinsip SOLID
 
| Prinsip | Penerapan |
|---------|-----------|
| **SRP** | `Pengaduan` memegang aturan status; `LayananPengaduan` mengoordinasikan proses; `KebijakanAkses` hanya mengatur hak lihat; `PengaduanRepositori` hanya SQL; route hanya HTTP |
| **OCP** | Kategori baru = objek baru di `DAFTAR_KATEGORI`; kanal notifikasi baru = subclass `KanalNotifikasi`; peran baru = subclass `Pengguna` |
| **LSP** | `TransisiStatusTidakValid` tetap tertangkap sebagai `ValueError`; repositori SQLite dan memori saling menggantikan; setiap kanal notifikasi dapat dipakai di tempat `KanalNotifikasi` |
| **ISP** | Kontrak dipecah: `RepositoriBaca`, `RepositoriTulis`, `PencariEmail`. `LayananLaporan` hanya membutuhkan `RepositoriBaca` |
| **DIP** | Layanan menerima repositori dan daftar kanal notifikasi lewat konstruktor; semua objek konkret dirakit di `create_app()` |
 
### Pembaruan Milestone 3
 
| Backlog | Hasil |
|---------|-------|
| B01 | Halaman Admin: Data Fasilitas (tambah, ubah, nonaktifkan), Akun Teknisi (buat, nonaktifkan, beban tugas), Riwayat Pemeliharaan (filter status) |
| B02 | `tests/test_repositori.py`: 11 tes repositori SQLite |
| B03 | Exception domain dan pemecahan kontrak repositori (ISP) |
| B04 | Kanal notifikasi abstrak: `NotifikasiWeb` (halaman notifikasi) dan `NotifikasiLog` (`instance/notifikasi.log`) |
| B05 | Tampilan baru bertema terang putih-biru (landing dan Beranda Pelapor dengan banner foto yang bisa digeser, login, dashboard dengan sidebar, form pengaduan bergaya lapor.go.id), pencarian, statistik, "Ingat saya", data demo |
| B06 | `tests/test_halaman.py` dan `tests/test_solid.py`, termasuk regresi bug catatan progres; `tests/test_carousel.py` untuk banner |
 
---
 
## Struktur Proyek
 
```
├── run.py                    # titik masuk aplikasi
├── config.py                 # SECRET_KEY dan path database
├── isi_data_demo.py          # mengisi data contoh untuk presentasi
├── requirements.txt
├── app/
│   ├── __init__.py           # create_app(): komposisi DIP, seed, blueprint, data sidebar
│   ├── routes/               # auth, pelapor, admin, teknisi, umum (pencarian), slide (daftar foto banner)
│   ├── services/             # layanan_akun, layanan_fasilitas, layanan_pengaduan,
│   │                         # layanan_laporan, kebijakan_akses, kanal_notifikasi
│   ├── models/               # pengguna, fasilitas, kategori, pengaduan, tugas, notifikasi, galat
│   ├── repositories/         # repositori (kontrak) + 4 repositori SQLite
│   ├── database/             # connection.py, schema.sql (7 tabel)
│   ├── templates/            # base.html, base_publik.html, landing.html, _carousel.html, auth/, pelapor/, admin/, teknisi/
│   └── static/               # css/style.css, js/main.js, images/ (logo-unja.png, slide/)
└── tests/                    # test_model, test_layanan, test_repositori, test_web,
                              # test_halaman, test_solid, test_carousel, fake_repositori
```
 
Tabel basis data: `users`, `facilities`, `complaints`, `status_history`, `maintenance_tasks`, `progress_notes`, `notifications`.
 
**Foto banner:** semua foto di `app/static/images/slide/` otomatis tampil sebagai banner yang bisa digeser (urut menurut nama berkas, format .jpg/.png/.webp, lanskap ±1920 px). Label foto diambil dari nama berkas, misalnya `02-gedung-hexagonal-universitas-jambi.jpg` → "Gedung Hexagonal Universitas Jambi". Warna latar di sekitar banner mengikuti warna dominan foto yang sedang tampil. Bila folder kosong, banner memakai gradasi biru.
 
---
 
## Cara Menjalankan
 
Prasyarat: Python 3.10+ dan Git.
 
```bash
# 1. Clone repositori
git clone <URL-REPOSITORI>
cd <nama-repositori>
 
# 2. Buat dan aktifkan virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
 
# 3. Instal dependensi
pip install -r requirements.txt
 
# 4. (Opsional, untuk presentasi) isi data contoh — sekali saja
python isi_data_demo.py
 
# 5. Jalankan aplikasi
python run.py
```
 
Buka `http://127.0.0.1:5000` di browser. Database SQLite (`instance/pengaduan.db`) dibuat otomatis saat aplikasi pertama kali dijalankan. Untuk mengulang dari awal, hapus folder `instance/`.
 
### Akun Demo
 
| Peran | Email | Kata sandi |
|-------|-------|------------|
| Admin | admin@kampus.test | admin123 |
| Teknisi | teknisi@kampus.test (dan rudi@kampus.test setelah data demo) | teknisi123 |
| Pelapor | asti@kampus.test, viana@kampus.test (setelah data demo), atau daftar lewat halaman registrasi | pelapor123 |
 
### Menjalankan Pengujian
 
```bash
# Semua tes
python -m unittest discover -v
 
# Per lapisan
python -m unittest tests.test_model -v
python -m unittest tests.test_repositori -v
python -m unittest tests.test_layanan -v
python -m unittest tests.test_web tests.test_halaman -v
python -m unittest tests.test_solid -v
python -m unittest tests.test_carousel -v
```
 
Pengujian mencakup skenario normal serta kasus negatif: registrasi email ganda (SK02), pengaduan tidak valid (SK06), loncat status (SK13), selesai tanpa catatan (SK17), dan teknisi mengakses tugas orang lain (SK18). Layanan juga diuji dengan repositori in-memory untuk membuktikan penerapan DIP.
 
---
 
## Rute Utama
 
| Fitur | Rute |
|-------|------|
| Halaman depan | `/` |
| Registrasi / Login / Logout | `POST /register`, `POST /login`, `GET /logout` |
| Beranda Pelapor | `/pelapor/beranda` |
| Pencarian | `/cari?q=...` |
| Ajukan pengaduan | `/pelapor/ajukan` |
| Pengaduan dan notifikasi saya | `/pelapor/pengaduan`, `/pelapor/notifikasi` |
| Daftar, verifikasi, tolak, tugaskan | `/admin/pengaduan`, `/admin/pengaduan/<id>/tugaskan` |
| Kelola fasilitas dan akun Teknisi | `/admin/fasilitas`, `/admin/teknisi` |
| Riwayat pemeliharaan | `/admin/riwayat` |
| Tugas teknisi | `/teknisi/tugas`, `/teknisi/tugas/<id>/selesai` |
 
## Aturan Bisnis Utama
 
- Registrasi mandiri hanya untuk Pelapor; akun Admin disediakan sejak awal, akun Teknisi dibuat Admin.
- Pengaduan baru berstatus *Diajukan* dan harus diverifikasi Admin sebelum ditugaskan.
- Penolakan wajib disertai alasan dan tidak dapat dilanjutkan.
- Penugasan hanya untuk Teknisi aktif; satu pengaduan hanya memiliki satu tugas.
- Teknisi hanya dapat melihat dan memperbarui tugas miliknya.
- Pengaduan *Selesai* wajib memiliki catatan penyelesaian.
- Fasilitas yang sudah ada di riwayat tidak dihapus permanen, hanya dinonaktifkan; fasilitas nonaktif tidak dapat dipilih untuk pengaduan baru. Akun nonaktif tidak dapat login.
- Setiap perubahan status dicatat sebagai riwayat dan dikirim sebagai notifikasi ke Pelapor.
 
## Di Luar Lingkup
 
Integrasi dengan sistem resmi Universitas Jambi, unggah foto kerusakan, lupa kata sandi lewat email, dan pengelolaan anggaran perbaikan.
 
## Rencana Milestone
 
| Milestone | Fokus | Pertemuan |
|-----------|-------|-----------|
| 1 | Analisis kebutuhan, use case, desain class, dan penerapan SOLID | 9 sampai 11 |
| 2 | Desain dan progres implementasi | 14 |
| 3 | Implementasi final, pengujian, dan presentasi (versi ini) | 15 sampai 16 |
 
