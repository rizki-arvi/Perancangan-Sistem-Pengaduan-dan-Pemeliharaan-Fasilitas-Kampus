"""Route yang dipakai semua peran: pencarian."""
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app.routes.auth_routes import pengguna_saat_ini, wajib_login

bp = Blueprint("umum", __name__)

RUTE_DETAIL = {"Pelapor": "pelapor.detail", "Admin": "admin.detail", "Teknisi": "teknisi.detail"}


@bp.route("/cari")
@wajib_login
def cari():
    pengguna = pengguna_saat_ini()
    kata = request.args.get("q", "")
    try:
        hasil = current_app.extensions["layanan_laporan"].cari(pengguna, kata)
    except ValueError as e:
        flash(str(e), "galat")
        hasil = {"pengaduan": [], "fasilitas": []}
    return render_template("cari.html", kata=kata, hasil=hasil,
                           rute_detail_hasil=RUTE_DETAIL[pengguna.peran])
