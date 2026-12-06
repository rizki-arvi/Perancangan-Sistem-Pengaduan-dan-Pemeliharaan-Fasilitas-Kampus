from functools import wraps

from flask import (Blueprint, current_app, flash, redirect, render_template,
                   request, session, url_for)

bp = Blueprint("auth", __name__)

BERANDA = {"Pelapor": "pelapor.beranda", "Admin": "admin.daftar", "Teknisi": "teknisi.tugas"}
TUJUAN_LANJUT = {"ajukan": "pelapor.ajukan", "status": "pelapor.daftar"}

def pengguna_saat_ini():
    id_pengguna = session.get("id_pengguna")
    if id_pengguna is None:
        return None
    pengguna = current_app.extensions["pengguna_repositori"].ambil_berdasarkan_id(id_pengguna)
    return pengguna if pengguna and pengguna.aktif else None

def wajib_login(fungsi):
    @wraps(fungsi)
    def bungkus(*a, **kw):
        if pengguna_saat_ini() is None:
            flash("Silakan login terlebih dahulu.", "galat")
            return redirect(url_for("auth.login"))
        return fungsi(*a, **kw)
    return bungkus

def wajib_peran(*peran):
    def dekorator(fungsi):
        @wraps(fungsi)
        @wajib_login
        def bungkus(*a, **kw):
            if pengguna_saat_ini().peran not in peran:
                flash("Anda tidak berhak mengakses halaman tersebut.", "galat")
                return redirect(url_for(BERANDA[pengguna_saat_ini().peran]))
            return fungsi(*a, **kw)
        return bungkus
    return dekorator

@bp.route("/")
def beranda():
    pengguna = pengguna_saat_ini()
    if pengguna:
        return redirect(url_for(BERANDA[pengguna.peran]))
    return render_template("landing.html")

@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            current_app.extensions["layanan_akun"].registrasi_pelapor(
                request.form.get("nama"), request.form.get("email"), request.form.get("password"))
            flash("Registrasi berhasil. Silakan login.", "sukses")
            return redirect(url_for("auth.login"))
        except (ValueError, PermissionError) as e:
            flash(str(e), "galat")
    return render_template("auth/register.html")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            pengguna = current_app.extensions["layanan_akun"].login(
                request.form.get("email"), request.form.get("password"))
            session.clear()
            session["id_pengguna"] = pengguna.id_pengguna
            session.permanent = bool(request.form.get("ingat"))  # Ingat saya: sesi 30 hari
            tujuan = TUJUAN_LANJUT.get(request.form.get("next"))
            if tujuan and pengguna.peran == "Pelapor":
                return redirect(url_for(tujuan))
            return redirect(url_for(BERANDA[pengguna.peran]))
        except (ValueError, PermissionError) as e:
            flash(str(e), "galat")
    return render_template("auth/login.html")

@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))