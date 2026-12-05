import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "instance", "pengaduan.db")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-kunci-rahasia")
    DATABASE = DATABASE
