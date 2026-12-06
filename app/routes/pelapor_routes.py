from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app.models.kategori import DAFTAR_KATEGORI
from app.routes.auth_routes import pengguna_saat_ini, wajib_peran

bp = Blueprint("pelapor", __name__, url_prefix="/pelapor")

def _l():
    return current_app.extensions["layanan_pengaduan"]

@bp.route("/beranda")
@wajib_peran("Pelapor")
def beranda():
    return render_template("pelapor/beranda.html")

@bp.route("/ajukan", methods=["GET", "POST"])
@wajib_peran("Pelapor")
def ajukan():
    if request.method == "POST":
        try:
            _l().buat_pengaduan(pengguna_saat_ini(), int(request.form.get("fasilitas") or 0),
                                request.form.get("kategori"), request.form.get("deskripsi"))
            flash("Pengaduan berhasil diajukan.", "sukses")
            return redirect(url_for("pelapor.daftar"))
        except (ValueError, PermissionError) as e:
            flash(str(e), "galat")
    fasilitas = current_app.extensions["layanan_fasilitas"].daftar_fasilitas(hanya_aktif=True)
    return render_template("pelapor/ajukan.html", fasilitas=fasilitas, kategori=DAFTAR_KATEGORI,
                           isian=request.form)

@bp.route("/pengaduan")
@wajib_peran("Pelapor")
def daftar():
    return render_template("pelapor/daftar.html",
                           daftar=_l().daftar_pengaduan(pengguna_saat_ini()))

@bp.route("/pengaduan/<int:id_pengaduan>")
@wajib_peran("Pelapor")
def detail(id_pengaduan):
    try:
        return render_template("pelapor/detail.html",
                               p=_l().ambil_pengaduan(pengguna_saat_ini(), id_pengaduan))
    except (ValueError, PermissionError) as e:
        flash(str(e), "galat")
        return redirect(url_for("pelapor.daftar"))

@bp.route("/notifikasi")
@wajib_peran("Pelapor")
def notifikasi():
    return render_template("pelapor/notifikasi.html",
                           daftar=_l().daftar_notifikasi(pengguna_saat_ini()))

@bp.route("/notifikasi/<int:id_notifikasi>/baca", methods=["POST"])
@wajib_peran("Pelapor")
def baca(id_notifikasi):
    try:
        _l().tandai_dibaca(pengguna_saat_ini(), id_notifikasi)
    except (ValueError, PermissionError) as e:
        flash(str(e), "galat")
    return redirect(url_for("pelapor.notifikasi"))