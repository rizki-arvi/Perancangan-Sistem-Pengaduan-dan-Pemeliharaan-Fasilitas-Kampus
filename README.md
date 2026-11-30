# Sistem Pengaduan dan Pemeliharaan Fasilitas Kampus (Milestone 2, Kelompok 5)

Python + Flask + SQLite, pendekatan OOP dan SOLID.

## Menjalankan
```
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python run.py                  # buka http://127.0.0.1:5000
```
## Menguji
```
python -m unittest discover -v
```
## Akun demo (dibuat otomatis saat pertama kali dijalankan)
| Peran   | Email               | Kata sandi  |
|---------|---------------------|-------------|
| Admin   | admin@kampus.test   | admin123    |
| Teknisi | teknisi@kampus.test | teknisi123  |
| Pelapor | daftar sendiri lewat /register | - |

## Struktur
`models/` logika domain (tanpa flask/sqlite3) | `repositories/` akses SQLite | `services/` logika bisnis |
`routes/` + `templates/` antarmuka web | `tests/` unit test (repositori memori membuktikan DIP).
Komposisi objek (DIP) dilakukan di `app/__init__.py::create_app()`.
