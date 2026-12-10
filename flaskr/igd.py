"""
ROUTE - hanya urusan HTTP: baca form, panggil service, tampilkan template.

SOLID:
  S : file ini tidak berisi aturan antrean maupun SQL.
  D : tempat satu-satunya objek dirakit (composition root):
      repository SQLite -> disuntikkan ke AntreanService.
"""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db
from .kunjungan import PRIORITAS
from .repository import SqliteKunjunganRepository
from .services import AntreanService

bp = Blueprint("igd", __name__)


def layanan():
    repo = SqliteKunjunganRepository(get_db())
    return AntreanService(repo, repo)


def get_kunjungan_atau_404(id):
    try:
        return layanan().ambil(id)
    except ValueError:
        abort(404, f"Kunjungan {id} tidak ada.")


@bp.route("/")
@login_required
def index():
    s = layanan()
    return render_template("igd/index.html", antrean=s.antrean(),
        diperiksa=s.sedang_diperiksa(), riwayat=s.riwayat(),
        ringkasan=s.ringkasan())



@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    if request.method == "POST":
        try:
            layanan().daftar_igd(request.form["nama"], request.form["umur"],
                                 request.form["jenis_kelamin"], request.form["keluhan"],
                                 request.form["prioritas"])
            return redirect(url_for("igd.index"))
        except ValueError as e:
            flash(str(e))
    return render_template("igd/create.html", prioritas=PRIORITAS)


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    k = get_kunjungan_atau_404(id)
    if request.method == "POST":
        try:
            layanan().ubah(id, request.form["nama"], request.form["umur"],
                           request.form["jenis_kelamin"], request.form["keluhan"],
                           request.form["prioritas"])
            return redirect(url_for("igd.index"))
        except ValueError as e:
            flash(str(e))
    return render_template("igd/update.html", k=k, prioritas=PRIORITAS)


@bp.route("/panggil", methods=("POST",))
@login_required
def panggil():
    try:
        layanan().panggil_berikutnya()
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("igd.index"))


@bp.route("/<int:id>/selesai", methods=("POST",))
@login_required
def selesai(id):
    try:
        layanan().selesaikan(id, request.form.get("diagnosis", ""))
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("igd.index"))
