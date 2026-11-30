"""Koneksi SQLite dan inisialisasi skema."""
import os
import sqlite3

_FOLDER = os.path.dirname(os.path.abspath(__file__))
PATH_DEFAULT = os.path.join(_FOLDER, "pengaduan.db")
PATH_SKEMA = os.path.join(_FOLDER, "schema.sql")

def get_connection(path=None):
    koneksi = sqlite3.connect(path or PATH_DEFAULT)
    koneksi.row_factory = sqlite3.Row
    koneksi.execute("PRAGMA foreign_keys = ON")
    return koneksi

def init_db(path=None):
    """Membuat semua tabel dari schema.sql bila belum ada."""
    with open(PATH_SKEMA, encoding="utf-8") as f:
        skema = f.read()
    koneksi = get_connection(path)
    try:
        koneksi.executescript(skema)
        koneksi.commit()
    finally:
        koneksi.close()