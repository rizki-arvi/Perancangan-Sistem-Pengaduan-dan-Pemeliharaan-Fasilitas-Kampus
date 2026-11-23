# Backlog Issue (satu baris = satu Issue di GitHub)

Sumber: hasil baca kode di repo. Cocokkan dengan dokumen Milestone 1 sebelum dikerjakan.

| No | Judul issue | Temuan di kode | File |
|---|---|---|---|
| 1 | Cocokkan fitur dengan Milestone 1 | Daftar fitur M1 belum dicek ke kode | Semua |
| 2 | Menu "Kelola Data Pengguna dan Fasilitas" untuk Admin | Ada di Admin.menu_tersedia, tidak ada di MenuAdmin | pengguna.py, main.py |
| 3 | Menu "Perbarui Progres Perbaikan" untuk Teknisi | Ada di Teknisi.menu_tersedia dan layanan.perbarui_progres, tidak ada di MenuTeknisi | main.py |
| 4 | Tampilkan riwayat status pengaduan | Pengaduan.riwayat ada, tidak pernah ditampilkan ke Pelapor | main.py, pengaduan.py |
| 5 | Kondisi fasilitas ikut berubah | Fasilitas.perbarui_kondisi tidak pernah dipanggil | layanan.py, fasilitas.py |
| 6 | Rapikan konstanta status ganda | Status didefinisikan di pengaduan.py, tugas.py, dan main.py | main.py, tugas.py |
| 7 | Satukan definisi menu per peran | Menu ada di pengguna.py dan main.py, bisa tidak sinkron | pengguna.py, main.py |
| 8 | Pisahkan skenario uji ke folder tests | Skenario uji ada di dalam main.py | main.py |
| 9 | Perbarui README dan dokumentasi | Sesuaikan setelah perubahan di atas | README.md |
