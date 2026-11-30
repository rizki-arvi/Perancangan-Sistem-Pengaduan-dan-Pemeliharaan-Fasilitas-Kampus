from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app.routes.auth_routes import pengguna_saat_ini, wajib_peran

bp = Blueprint("teknisi", __name__, url_prefix="/teknisi")


def _l():
    return current_app.extensions["layanan_pengaduan"]


@bp.route("/tugas")
@wajib_peran("Teknisi")
def tugas():
    return render_template("teknisi/tugas.html", daftar=_l().daftar_pengaduan(pengguna_saat_ini()))


@bp.route("/tugas/<int:id_pengaduan>")
@wajib_peran("Teknisi")
def detail(id_pengaduan):
    try:
        return render_template("teknisi/detail.html",
                               p=_l().ambil_pengaduan(pengguna_saat_ini(), id_pengaduan))
    except (ValueError, PermissionError) as e:
        flash(str(e), "galat")
        return redirect(url_for("teknisi.tugas"))


def _aksi(fungsi, id_pengaduan, pesan_sukses):
    try:
        fungsi()
        flash(pesan_sukses, "sukses")
    except (ValueError, PermissionError) as e:
        flash(str(e), "galat")
    return redirect(url_for("teknisi.detail", id_pengaduan=id_pengaduan))


@bp.route("/tugas/<int:id_pengaduan>/mulai", methods=["POST"])
@wajib_peran("Teknisi")
def mulai(id_pengaduan):
    return _aksi(lambda: _l().mulai_perbaikan(pengguna_saat_ini(), id_pengaduan),
                 id_pengaduan, "Perbaikan dimulai.")


@bp.route("/tugas/<int:id_pengaduan>/catatan", methods=["POST"])
@wajib_peran("Teknisi")
def catatan(id_pengaduan):
    return _aksi(lambda: _l().tambah_catatan(pengguna_saat_ini(), id_pengaduan,
                                             request.form.get("isi")),
                 id_pengaduan, "Catatan progres ditambahkan.")


@bp.route("/tugas/<int:id_pengaduan>/selesai", methods=["POST"])
@wajib_peran("Teknisi")
def selesai(id_pengaduan):
    return _aksi(lambda: _l().selesaikan(pengguna_saat_ini(), id_pengaduan,
                                         request.form.get("catatan")),
                 id_pengaduan, "Perbaikan diselesaikan.")
