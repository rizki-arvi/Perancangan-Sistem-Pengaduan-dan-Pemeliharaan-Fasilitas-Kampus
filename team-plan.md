# Team Plan - Kelompok 5

Proyek: Perancangan Sistem Pengaduan dan Pemeliharaan Fasilitas Kampus (Python, OOP, SOLID).
Mata kuliah: Analisis dan Desain Pemrograman Berorientasi Objek.
Bentuk aplikasi saat ini: konsol (CLI), data di memori.

## Jobdesk (usulan, ubah sesuai kesepakatan kelompok)
| Anggota | Peran | Tanggung jawab | File utama |
|---|---|---|---|
| Rizki Arvi Passa | Koordinator | Repo, Kanban, review PR, integrasi ke main | layanan.py, main.py, docs/ |
| Viana Nurlita | Pengguna dan fasilitas | Class pengguna, fasilitas, menu kelola data | pengguna.py, fasilitas.py |
| Asti Oktapianti | Pengaduan dan tugas | Alur status, kategori, tugas pemeliharaan | pengaduan.py, kategori.py, tugas.py |
| Kayla Inayah | Notifikasi dan pengujian | Kanal notifikasi, skenario uji, README | notifikasi.py, README.md |

## Aturan kerja (mengikuti materi Pak Pariyadi, bab 4 dan 11)
1. Ambil issue berstatus Ready. Pindah kartu ke In Progress.
2. Dari main terbaru: `git switch -c feat/<no-issue>-<nama-singkat>`.
3. Kerjakan, jalankan `python main.py --uji`, commit, push.
4. Buka pull request. Tulis "Closes #N". Kartu ke Review.
5. Satu rekan baca diff. Koordinator merge. Kartu ke Done.
6. Maksimal dua kartu In Progress per orang.
7. Jangan push langsung ke main.

## Definition of Done
- Sesuai kebutuhan di Milestone 1.
- `python main.py --uji` lulus semua.
- Tidak ada file log atau database di commit.
