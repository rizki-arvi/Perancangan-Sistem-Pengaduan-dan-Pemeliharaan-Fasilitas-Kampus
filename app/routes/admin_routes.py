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
    try:
        filter_status = StatusPengaduan(status) if status else None
    except ValueError:  # nilai status di URL tidak dikenal
        filter_status, status = None, None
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

# ---------------- B01: Data Fasilitas (F02) ----------------
def _fasilitas_svc():
    return current_app.extensions["layanan_fasilitas"]


@bp.route("/fasilitas", methods=["GET", "POST"])
@wajib_peran("Admin")
def fasilitas():
    if request.method == "POST":
        try:
            _fasilitas_svc().tambah_fasilitas(pengguna_saat_ini(), request.form.get("nama"),
                                              request.form.get("lokasi"), request.form.get("kondisi"))
            flash("Fasilitas berhasil ditambahkan.", "sukses")
            return redirect(url_for("admin.fasilitas"))
        except (ValueError, PermissionError) as e:
            flash(str(e), "galat")
    return render_template("admin/fasilitas.html", daftar=_fasilitas_svc().daftar_fasilitas(),
                           isian=request.form)


@bp.route("/fasilitas/<int:id_fasilitas>/ubah", methods=["GET", "POST"])
@wajib_peran("Admin")
def ubah_fasilitas(id_fasilitas):
    try:
        f = _fasilitas_svc().ambil_fasilitas(id_fasilitas)
    except ValueError as e:
        flash(str(e), "galat")
        return redirect(url_for("admin.fasilitas"))
    if request.method == "POST":
        try:
            _fasilitas_svc().ubah_fasilitas(pengguna_saat_ini(), id_fasilitas, request.form.get("nama"),
                                            request.form.get("lokasi"), request.form.get("kondisi"))
            flash("Data fasilitas diperbarui.", "sukses")
            return redirect(url_for("admin.fasilitas"))
        except (ValueError, PermissionError) as e:
            flash(str(e), "galat")
    return render_template("admin/ubah_fasilitas.html", f=f)


@bp.route("/fasilitas/<int:id_fasilitas>/nonaktifkan", methods=["POST"])
@wajib_peran("Admin")
def nonaktifkan_fasilitas(id_fasilitas):
    try:
        _fasilitas_svc().nonaktifkan_fasilitas(pengguna_saat_ini(), id_fasilitas)
        flash("Fasilitas dinonaktifkan dan tidak bisa dipilih pada pengaduan baru.", "sukses")
    except (ValueError, PermissionError) as e:
        flash(str(e), "galat")
    return redirect(url_for("admin.fasilitas"))


# ---------------- B01: Akun Teknisi (F13) ----------------
def _akun():
    return current_app.extensions["layanan_akun"]


@bp.route("/teknisi", methods=["GET", "POST"])
@wajib_peran("Admin")
def teknisi():
    if request.method == "POST":
        try:
            _akun().buat_akun_teknisi(pengguna_saat_ini(), request.form.get("nama"),
                                      request.form.get("email"), request.form.get("password"))
            flash("Akun Teknisi berhasil dibuat.", "sukses")
            return redirect(url_for("admin.teknisi"))
        except (ValueError, PermissionError) as e:
            flash(str(e), "galat")
    beban = {}
    for p in _l().daftar_pengaduan(pengguna_saat_ini()):
        if p.tugas and not p.tugas.sudah_selesai:
            beban[p.tugas.teknisi.id_pengguna] = beban.get(p.tugas.teknisi.id_pengguna, 0) + 1
    return render_template("admin/teknisi.html", daftar=_akun().daftar_teknisi(), beban=beban,
                           isian=request.form)


@bp.route("/teknisi/<int:id_pengguna>/nonaktifkan", methods=["POST"])
@wajib_peran("Admin")
def nonaktifkan_teknisi(id_pengguna):
    try:
        _akun().nonaktifkan_akun(pengguna_saat_ini(), id_pengguna)
        flash("Akun Teknisi dinonaktifkan dan tidak bisa login maupun ditugaskan.", "sukses")
    except (ValueError, PermissionError) as e:
        flash(str(e), "galat")
    return redirect(url_for("admin.teknisi"))


# ---------------- B01: Riwayat Pemeliharaan ----------------
@bp.route("/riwayat")
@wajib_peran("Admin")
def riwayat():
    status = request.args.get("status")
    try:
        filter_status = StatusPengaduan(status) if status else None
    except ValueError:
        filter_status, status = None, None
    daftar = current_app.extensions["layanan_laporan"].riwayat_pemeliharaan(
        pengguna_saat_ini(), filter_status)
    pilihan = [StatusPengaduan.DITUGASKAN, StatusPengaduan.DALAM_PERBAIKAN, StatusPengaduan.SELESAI]
    return render_template("admin/riwayat.html", daftar=daftar, pilihan=pilihan, dipilih=status)
