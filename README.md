# Sistem Pengaduan dan Pemeliharaan Fasilitas Kampus Berbasis Python

Perancangan dan prototipe aplikasi web untuk mencatat pengaduan kerusakan fasilitas kampus, mulai dari pelaporan hingga penyelesaian perbaikan. Dibangun dengan **Python (Flask)** dan **SQLite** menggunakan pendekatan **Object-Oriented Programming (OOP)** dengan prinsip **SOLID** sebagai pedoman desain.

Proyek mata kuliah **Pemrograman Berorientasi Objek (ISP132)**, Program Studi S1 Sistem Informasi, Fakultas Sains dan Teknologi, Universitas Jambi.

> **Catatan:** ini adalah prototipe untuk keperluan pembelajaran. Prioritas dan target waktu penanganan adalah asumsi kelompok untuk simulasi, bukan ketentuan resmi Universitas Jambi. Sistem tidak terintegrasi dengan sistem resmi kampus.

**Status:** Milestone 2 (Desain dan Progres Implementasi), versi terbaru dari rancangan Milestone 1 (revisi).

---

## Anggota Kelompok 5

| Nama | NIM | Peran pada Milestone 2 |
|------|-----|------------------------|
| Asti Oktapianti | F1E125072 | Models (inti OOP), laporan desain/OOP/SOLID |
| Rizki Arvi Passa | F1E125054 | Database dan Repositori, struktur file, flowchart |
| Kayla Innayah | F1E125074 | Layanan (logika bisnis), pengujian |
| Viana Nurlita | F1E125018 | Koordinator, routes/antarmuka web, integrasi |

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

Fitur lintas peran: validasi data, pembatasan akses sesuai peran, kata sandi disimpan sebagai hash (PBKDF2 + salt), serta pencatatan riwayat dan notifikasi pada setiap perubahan status.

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
| **Layanan** | `LayananAkun`, `LayananFasilitas`, `LayananPengaduan` | Mengoordinasikan proses bisnis dan memeriksa aktor yang berwenang |
| **Repositori** | `Repositori` (abstrak), `PenggunaRepositori`, `FasilitasRepositori`, `PengaduanRepositori`, `NotifikasiRepositori` | Menyimpan dan mengambil data dari SQLite |

Alur panggilan: **route** -> **layanan** -> **model** -> **repositori**.

### Penerapan Konsep OOP

| Konsep | Penerapan |
|--------|-----------|
| Class dan object | Setiap entitas domain adalah class, misalnya `LayananAkun.registrasi_pelapor()` membuat objek `Pelapor` |
| Enkapsulasi | `Pengaduan._status` hanya berubah lewat `ubah_status()`; `Pengguna._password_hash` hanya lewat `atur_password()` |
| Inheritance | `Pengguna` -> `Pelapor`, `Admin`, `Teknisi` |
| Abstraction | `Pengguna(ABC)` dan `Repositori(ABC)` |
| Polimorfisme | `peran` dan `daftar_menu()` dipanggil tanpa mengetahui subclass; menu pada `base.html` berasal dari `daftar_menu()` |

### Penerapan Prinsip SOLID

| Prinsip | Penerapan |
|---------|-----------|
| **SRP** | `Pengaduan` memegang data dan aturan status; `LayananPengaduan` mengoordinasikan proses; `PengaduanRepositori` menangani penyimpanan |
| **OCP** | Kategori baru cukup menambah objek `KategoriPengaduan`; peran baru berupa subclass `Pengguna`; penyimpanan baru berupa subclass `Repositori` |
| **LSP** | `Pelapor`, `Admin`, `Teknisi` dapat dipakai di tempat `Pengguna`; repositori SQLite dan repositori memori memenuhi kontrak yang sama |
| **ISP** | `Repositori` hanya berisi tiga method umum (`simpan`, `ambil_semua`, `ambil_berdasarkan_id`); `cari_berdasarkan_email` hanya ada di `PenggunaRepositori` |
| **DIP** | Layanan menerima objek `Repositori` lewat konstruktor; komposisi dilakukan di `create_app()` |

### Keputusan Desain pada Milestone 2

Beberapa penyesuaian terhadap Milestone 1 (revisi), yang juga dicatat di laporan:

- Akses data memakai **class `Repositori`** (mengikuti struktur file dan penerapan ISP/DIP pada Milestone 1), sedangkan `database/connection.py` hanya berisi `get_connection()` dan `init_db()`.
- `RiwayatStatus` dan `StatusPengaduan` berada di `models/pengaduan.py`; `Prioritas` berada di `models/kategori.py`.
- Pemeriksaan "fasilitas harus aktif" dilakukan di `Pengaduan.ajukan()`, bukan di konstruktor, agar pengaduan lama tetap dapat dimuat walau fasilitasnya kemudian dinonaktifkan.
- Ditambahkan folder `tests/`, `requirements.txt`, dan `README.md` sebagai bukti pengujian dan petunjuk menjalankan. Tidak ada class domain baru.

---

## Struktur Proyek

```
<nama-repositori>/
├── run.py                    # titik masuk aplikasi
├── config.py                 # SECRET_KEY dan path database
├── requirements.txt
├── README.md
├── app/
│   ├── __init__.py           # create_app(): init_db, komposisi DIP, seed, blueprint
│   ├── routes/
│   │   ├── auth_routes.py        # login, registrasi, logout, dekorator hak akses
│   │   ├── pelapor_routes.py
│   │   ├── admin_routes.py
│   │   └── teknisi_routes.py
│   ├── services/
│   │   ├── layanan_akun.py
│   │   ├── layanan_fasilitas.py
│   │   └── layanan_pengaduan.py
│   ├── models/
│   │   ├── pengguna.py           # Pengguna, Pelapor, Admin, Teknisi
│   │   ├── fasilitas.py
│   │   ├── kategori.py           # Prioritas, KategoriPengaduan
│   │   ├── pengaduan.py          # StatusPengaduan, RiwayatStatus, Pengaduan
│   │   ├── tugas.py              # TugasPemeliharaan
│   │   └── notifikasi.py
│   ├── repositories/
│   │   ├── repositori.py         # Repositori (abstrak)
│   │   ├── repositori_pengguna.py
│   │   ├── repositori_fasilitas.py
│   │   ├── repositori_pengaduan.py
│   │   └── repositori_notifikasi.py
│   ├── database/
│   │   ├── connection.py         # get_connection(), init_db()
│   │   └── schema.sql            # 7 tabel
│   ├── templates/            # base.html, auth/, pelapor/, admin/, teknisi/
│   └── static/               # css/, js/, images/
└── tests/
    ├── fake_repositori.py        # repositori in-memory (bukti DIP)
    ├── test_model.py
    ├── test_repositori.py
    └── test_layanan.py
```

Tabel basis data: `users`, `facilities`, `complaints`, `status_history`, `maintenance_tasks`, `progress_notes`, `notifications`. Satu pengaduan hanya boleh memiliki satu tugas (constraint `UNIQUE` pada `maintenance_tasks.complaint_id`).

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

# 4. Jalankan aplikasi
python run.py
```

Buka `http://127.0.0.1:5000` di browser. Database SQLite dibuat otomatis saat aplikasi pertama kali dijalankan (`init_db()`), beserta data demo.

### Akun Demo

> ⚠️ **Isi sebelum dikumpulkan:** ganti dengan akun demo yang dibuat pada langkah seed di `create_app()`.

| Peran | Email | Kata sandi |
|-------|-------|------------|
| Admin | _(isi)_ | _(isi)_ |
| Teknisi | _(isi)_ | _(isi)_ |
| Pelapor | daftar sendiri lewat halaman registrasi | |

### Menjalankan Pengujian

```bash
# Semua tes
python -m unittest discover -v

# Per lapisan
python -m unittest tests.test_model -v
python -m unittest tests.test_repositori -v
python -m unittest tests.test_layanan -v
```

Pengujian mencakup skenario normal serta kasus negatif: registrasi email ganda (SK02), pengaduan tidak valid (SK06), loncat status (SK13), selesai tanpa catatan (SK17), dan teknisi mengakses tugas orang lain (SK18). Layanan juga diuji dengan repositori in-memory untuk membuktikan penerapan DIP.

---

## Rute Utama

| Fitur | Rute |
|-------|------|
| Registrasi / Login / Logout | `POST /register`, `POST /login`, `GET /logout` |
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

Integrasi dengan sistem resmi Universitas Jambi, unggah foto kerusakan, dan pengelolaan anggaran perbaikan.

## Rencana Milestone

| Milestone | Fokus | Pertemuan |
|-----------|-------|-----------|
| 1 | Analisis kebutuhan, use case, desain class, dan penerapan SOLID | 9 sampai 11 |
| 2 | Desain dan progres implementasi (dokumen ini) | 14 |
| 3 | Implementasi final, pengujian, dan presentasi | 15 sampai 16 |
