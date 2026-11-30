import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-di-produksi")
DATABASE = os.path.join(BASE_DIR, "app", "database", "pengaduan.db")
