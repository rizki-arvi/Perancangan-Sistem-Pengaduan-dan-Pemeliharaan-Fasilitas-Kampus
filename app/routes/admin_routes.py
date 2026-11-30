from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app.models.pengaduan import StatusPengaduan
from app.routes.auth_routes import pengguna_saat_ini, wajib_peran

bp = Blueprint("admin", __name__, url_prefix="/admin")


def _l():
    return current_app.extensions["layanan_pengaduan"]


@bp.route("/pengaduan")
@wajib_peran("Admin")
def daftar():
    status = request.args.get("status")
    filter_status = StatusPengaduan(status) if status else None
    return render_template("admin/daftar.html", status_semua=list(StatusPengaduan),
                           dipilih=status, daftar=_l().daftar_pengaduan(
                               pengguna_saat_ini(), filter_status))


@bp.route("/pengaduan/<int:id_pengaduan>")
@wajib_peran("Admin")
def detail(id_pengaduan):
    try:
        p = _l().ambil_pengaduan(pengguna_saat_ini(), id_pengaduan)
    except (ValueError, PermissionError) as e:
        flash(str(e), "galat")
        return redirect(url_for("admin.daftar"))
    teknisi = current_app.extensions["layanan_akun"].daftar_teknisi(hanya_aktif=True)
    return render_template("admin/detail.html", p=p, teknisi=teknisi)


def _aksi(fungsi, id_pengaduan, pesan_sukses):
    try:
        fungsi()
        flash(pesan_sukses, "sukses")
    except (ValueError, PermissionError) as e:
        flash(str(e), "galat")
    return redirect(url_for("admin.detail", id_pengaduan=id_pengaduan))


@bp.route("/pengaduan/<int:id_pengaduan>/verifikasi", methods=["POST"])
@wajib_peran("Admin")
def verifikasi(id_pengaduan):
    return _aksi(lambda: _l().verifikasi(pengguna_saat_ini(), id_pengaduan),
                 id_pengaduan, "Pengaduan diverifikasi.")


@bp.route("/pengaduan/<int:id_pengaduan>/tolak", methods=["POST"])
@wajib_peran("Admin")
def tolak(id_pengaduan):
    return _aksi(lambda: _l().tolak(pengguna_saat_ini(), id_pengaduan, request.form.get("alasan")),
                 id_pengaduan, "Pengaduan ditolak.")


@bp.route("/pengaduan/<int:id_pengaduan>/tugaskan", methods=["POST"])
@wajib_peran("Admin")
def tugaskan(id_pengaduan):
    return _aksi(lambda: _l().tugaskan(pengguna_saat_ini(), id_pengaduan,
                                       int(request.form.get("teknisi") or 0)),
                 id_pengaduan, "Teknisi ditugaskan.")
