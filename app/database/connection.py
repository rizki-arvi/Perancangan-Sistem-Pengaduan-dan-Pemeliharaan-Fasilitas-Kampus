import os
import sqlite3
from contextlib import closing

try:
    import config
except ImportError:
    config = None

_FOLDER = os.path.dirname(os.path.abspath(__file__))
LOKASI_SCHEMA = os.path.join(_FOLDER, "schema.sql")
PATH_CADANGAN = os.path.join(_FOLDER, "pengaduan.db")


def _path_bawaan():
    """Ambil path dari config.DATABASE, atau pakai path relatif bila config tidak ada."""
    return getattr(config, "DATABASE", None) or PATH_CADANGAN


def get_connection(path=None):
    """Buka koneksi SQLite dengan row_factory Row dan foreign key aktif."""
    koneksi = sqlite3.connect(path or _path_bawaan())
    koneksi.row_factory = sqlite3.Row
    koneksi.execute("PRAGMA foreign_keys = ON")
    return koneksi


def init_db(path=None):
    """Buat semua tabel dari schema.sql; aman dijalankan berulang kali."""
    tujuan = path or _path_bawaan()
    if tujuan != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(tujuan)), exist_ok=True)
    with open(LOKASI_SCHEMA, encoding="utf-8") as berkas:
        skrip = berkas.read()
    with closing(get_connection(tujuan)) as koneksi:
        koneksi.executescript(skrip)
        koneksi.commit()