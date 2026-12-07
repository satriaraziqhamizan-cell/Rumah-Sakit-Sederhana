"""
=====================================================================
MODUL ANGGOTA 4 (bagian 2) - TAMPILAN FLASK
=====================================================================
Dipisah dari anggota4_sistem.py pada tahap perbaikan (prinsip SRP):
  - anggota4_sistem.py   : logika sistem (RumahSakit) + penyimpanan data
  - anggota4_tampilan.py : template HTML + route Flask

Cara menjalankan:  python anggota4_sistem.py   -> buka http://127.0.0.1:5000
                   (atau langsung: python anggota4_tampilan.py)
"""
import os

from flask import Flask, flash, redirect, render_template, request, url_for
from jinja2 import DictLoader

from anggota2_kunjungan_antrean import PRIORITAS, Kunjungan
from anggota4_sistem import RumahSakit


# =====================================================================
#  TAMPILAN FLASK
# =====================================================================
TEMPLATES = {
    "base.html": """<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ judul }} - SI IGD</title>
<style>
 body{font-family:system-ui,sans-serif;margin:0;background:#f4f6f8;color:#222}
 nav{background:#b71c1c;padding:12px 20px}
 nav a{color:#fff;margin-right:18px;text-decoration:none;font-weight:600}
 main{max-width:960px;margin:24px auto;padding:0 16px}
 .card{background:#fff;border-radius:8px;padding:18px;margin-bottom:18px;box-shadow:0 1px 3px #0002}
 .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}
 .stat{font-size:2rem;font-weight:700;color:#b71c1c}
 table{width:100%;border-collapse:collapse}
 th,td{text-align:left;padding:8px;border-bottom:1px solid #ddd;font-size:.92rem}
 input,select,textarea{padding:8px;margin:4px 6px 4px 0;border:1px solid #bbb;border-radius:5px}
 button,.btn{background:#b71c1c;color:#fff;border:0;padding:8px 14px;border-radius:5px;cursor:pointer;text-decoration:none;font-size:.9rem}
 .ok{background:#e8f5e9;border-left:4px solid #2e7d32;padding:10px;margin-bottom:12px}
 .err{background:#ffebee;border-left:4px solid #c62828;padding:10px;margin-bottom:12px}
 .p1{color:#c62828;font-weight:700}.p2{color:#f9a825;font-weight:700}.p3{color:#2e7d32;font-weight:700}
</style></head><body>
<nav><a href="{{ url_for('dashboard') }}">Dashboard</a>
<a href="{{ url_for('data_pasien') }}">Data Pasien</a>
<a href="{{ url_for('pendaftaran_igd') }}">Pendaftaran IGD</a>
<a href="{{ url_for('antrean_igd') }}">Antrean IGD</a>
<a href="{{ url_for('pemeriksaan') }}">Pemeriksaan</a>
<a href="{{ url_for('riwayat') }}">Riwayat</a></nav>
<main>
{% with pesan = get_flashed_messages(with_categories=true) %}
 {% for kategori, isi in pesan %}<div class="{{ 'ok' if kategori == 'ok' else 'err' }}">{{ isi }}</div>{% endfor %}
{% endwith %}
<h2>{{ judul }}</h2>
{% block isi %}{% endblock %}
</main></body></html>""",

    "dashboard.html": """{% extends 'base.html' %}{% block isi %}
<div class="grid">
 <div class="card">Total Pasien<div class="stat">{{ l.total_pasien }}</div></div>
 <div class="card">Menunggu<div class="stat">{{ l.menunggu }}</div></div>
 <div class="card">Sedang Diperiksa<div class="stat">{{ l.diperiksa }}</div></div>
 <div class="card">Selesai<div class="stat">{{ l.selesai }}</div></div>
 <div class="card">Total Biaya<div class="stat" style="font-size:1.3rem">{{ rp(l.total_biaya) }}</div></div>
</div>
<div class="card"><b>Alur demo:</b> Data Pasien &rarr; Pendaftaran IGD &rarr; Antrean (panggil) &rarr; Pemeriksaan (tindakan) &rarr; Selesai &rarr; Riwayat.</div>
{% endblock %}""",

    "pasien.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><b>Registrasi Pasien Baru</b>
<form method="post" action="{{ url_for('tambah_pasien') }}">
 <input name="nama" placeholder="Nama pasien" required>
 <input name="umur" type="number" min="0" max="120" placeholder="Umur" required>
 <select name="jenis_kelamin"><option value="L">Laki-laki</option><option value="P">Perempuan</option></select>
 <button>Daftarkan</button></form></div>
<div class="card"><form method="get">
 <input name="q" value="{{ q }}" placeholder="Cari nama / nomor RM"><button>Cari</button></form><br>
<table><tr><th>No. RM</th><th>Nama</th><th>Umur</th><th>JK</th><th>Kategori</th><th></th></tr>
{% for p in daftar %}<tr><td>{{ p.no_rm }}</td><td>{{ p.nama }}</td><td>{{ p.umur }}</td>
<td>{{ p.jenis_kelamin }}</td><td>{{ p.tampilkan_kategori() }}</td>
<td><a href="{{ url_for('ubah_pasien', no_rm=p.no_rm) }}">Ubah</a></td></tr>
{% else %}<tr><td colspan="6">Belum ada data.</td></tr>{% endfor %}</table></div>
{% endblock %}""",

    "ubah_pasien.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><form method="post">
 <input name="nama" value="{{ p.nama }}" required>
 <input name="umur" type="number" value="{{ p.umur }}" required>
 <select name="jenis_kelamin">
  <option value="L" {{ 'selected' if p.jenis_kelamin == 'L' }}>Laki-laki</option>
  <option value="P" {{ 'selected' if p.jenis_kelamin == 'P' }}>Perempuan</option></select>
 <button>Simpan Perubahan</button></form></div>{% endblock %}""",

    "pendaftaran.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><form method="post">
 <select name="no_rm" required><option value="">-- pilih pasien --</option>
 {% for p in pasien %}<option value="{{ p.no_rm }}">{{ p.no_rm }} - {{ p.nama }}</option>{% endfor %}</select><br>
 <textarea name="keluhan" rows="3" cols="50" placeholder="Keluhan pasien" required></textarea><br>
 <select name="prioritas">{% for k, v in prioritas.items() %}<option value="{{ k }}">{{ v }}</option>{% endfor %}</select>
 <button>Daftarkan ke IGD</button></form>
 <small>Penentuan prioritas hanya simulasi pembelajaran, bukan penilaian medis.</small></div>{% endblock %}""",

    "antrean.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><b>Antrean Menunggu</b>
<form method="post" action="{{ url_for('panggil') }}" style="float:right"><button>Panggil Berikutnya</button></form>
<table><tr><th>No.</th><th>ID</th><th>Pasien</th><th>Keluhan</th><th>Prioritas</th></tr>
{% for k in antrean %}<tr><td>{{ k.nomor_antrean }}</td><td>{{ k.id }}</td><td>{{ k.pasien.nama }}</td>
<td>{{ k.keluhan }}</td><td class="p{{ k.prioritas }}">{{ k.label_prioritas }}</td></tr>
{% else %}<tr><td colspan="5">Antrean kosong.</td></tr>{% endfor %}</table></div>{% endblock %}""",

    "pemeriksaan.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><b>Pasien Sedang Diperiksa</b><table>
<tr><th>ID</th><th>Pasien</th><th>Keluhan</th><th></th></tr>
{% for k in diperiksa %}<tr><td>{{ k.id }}</td><td>{{ k.pasien.nama }}</td><td>{{ k.keluhan }}</td>
<td><a class="btn" href="{{ url_for('detail_pemeriksaan', id_k=k.id) }}">Periksa</a></td></tr>
{% else %}<tr><td colspan="4">Tidak ada pasien yang sedang diperiksa.</td></tr>{% endfor %}</table></div>{% endblock %}""",

    "detail_pemeriksaan.html": """{% extends 'base.html' %}{% block isi %}
<div class="card">{{ k.pasien.tampilkan_data() }}<br>Keluhan: {{ k.keluhan }}
 (<span class="p{{ k.prioritas }}">{{ k.label_prioritas }}</span>)</div>
<div class="card"><b>Catat Tindakan</b>
<form method="post" action="{{ url_for('tambah_tindakan', id_k=k.id) }}">
 <select name="indeks">{% for t in katalog %}<option value="{{ loop.index0 }}">{{ t.tampilkan_tindakan() }}</option>{% endfor %}</select>
 <button>Tambah</button></form><br>
<table><tr><th>Tindakan</th><th>Biaya</th></tr>
{% for t in k.tindakan %}<tr><td>{{ t.nama_tindakan }}</td><td>{{ rp(t.biaya) }}</td></tr>
{% else %}<tr><td colspan="2">Belum ada tindakan.</td></tr>{% endfor %}
<tr><th>Total</th><th>{{ rp(total) }}</th></tr></table></div>
<div class="card"><form method="post" action="{{ url_for('selesai', id_k=k.id) }}">
 <input name="diagnosis" placeholder="Diagnosis sederhana" required size="40">
 <button>Selesaikan Kunjungan</button></form></div>{% endblock %}""",

    "riwayat.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><table>
<tr><th>ID</th><th>Pasien</th><th>Keluhan</th><th>Diagnosis</th><th>Tindakan</th><th>Total Biaya</th></tr>
{% for k in riwayat %}<tr><td>{{ k.id }}</td><td>{{ k.pasien.nama }}</td><td>{{ k.keluhan }}</td>
<td>{{ k.diagnosis }}</td><td>{% for t in k.tindakan %}{{ t.nama_tindakan }}{{ ', ' if not loop.last }}{% endfor %}</td>
<td>{{ rp(k.total_biaya) }}</td></tr>
{% else %}<tr><td colspan="6">Belum ada kunjungan selesai.</td></tr>{% endfor %}</table></div>{% endblock %}""",
}


def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


def buat_app(nama_file="data_igd.json", rs=None):
    """rs boleh diisi objek RumahSakit dari luar (mis. untuk uji) -> DIP."""
    app = Flask(__name__)
    app.secret_key = os.environ.get("IGD_SECRET_KEY", "igd-oop-demo")   # demo; ganti saat dipakai nyata
    app.jinja_loader = DictLoader(TEMPLATES)
    app.jinja_env.globals["rp"] = rupiah
    rs = rs if rs is not None else RumahSakit(nama_file)

    def tampil(nama, judul, **konteks):
        return render_template(nama, judul=judul, **konteks)

    def coba(aksi, pesan_sukses, tujuan, **tujuan_args):
        """Menjalankan aksi; menangkap ValueError sebagai pesan kesalahan."""
        try:
            hasil = aksi()
            flash(pesan_sukses(hasil) if callable(pesan_sukses) else pesan_sukses, "ok")
        except ValueError as e:
            flash(str(e), "err")
        return redirect(url_for(tujuan, **tujuan_args))

    @app.route("/")
    def dashboard():
        return tampil("dashboard.html", "Dashboard IGD", l=rs.laporan())

    @app.route("/pasien")
    def data_pasien():
        q = request.args.get("q", "")
        return tampil("pasien.html", "Data Pasien", daftar=rs.cari_pasien(q), q=q)

    @app.route("/pasien/tambah", methods=["POST"])
    def tambah_pasien():
        f = request.form
        return coba(lambda: rs.registrasi(f["nama"], f["umur"], f["jenis_kelamin"]),
                    lambda p: f"Pasien terdaftar dengan nomor {p.no_rm}.", "data_pasien")

    @app.route("/pasien/<no_rm>/ubah", methods=["GET", "POST"])
    def ubah_pasien(no_rm):
        p = rs.pasien.get(no_rm)
        if p is None:
            flash("Pasien tidak ditemukan.", "err")
            return redirect(url_for("data_pasien"))
        if request.method == "POST":
            f = request.form
            # [B-02] lewat RumahSakit.ubah_pasien agar Kunjungan ikut memakai objek pasien terbaru
            return coba(lambda: rs.ubah_pasien(no_rm, f["nama"], f["umur"], f["jenis_kelamin"]),
                        "Data pasien diperbarui.", "data_pasien")
        return tampil("ubah_pasien.html", f"Ubah Data {no_rm}", p=p)

    @app.route("/igd/daftar", methods=["GET", "POST"])
    def pendaftaran_igd():
        if request.method == "POST":
            f = request.form
            return coba(lambda: rs.daftar_igd(f["no_rm"], f["keluhan"], f["prioritas"]),
                        lambda k: f"Kunjungan {k.id} masuk antrean #{k.nomor_antrean}.",
                        "antrean_igd")
        return tampil("pendaftaran.html", "Pendaftaran IGD",
                      pasien=rs.daftar_pasien, prioritas=PRIORITAS)

    @app.route("/antrean")
    def antrean_igd():
        return tampil("antrean.html", "Antrean IGD", antrean=rs.antrean.tampilkan_antrean())

    @app.route("/antrean/panggil", methods=["POST"])
    def panggil():
        return coba(rs.panggil_berikutnya,
                    lambda k: f"Memanggil {k.pasien.nama} ({k.id}).", "pemeriksaan")

    @app.route("/pemeriksaan")
    def pemeriksaan():
        return tampil("pemeriksaan.html", "Pemeriksaan",
                      diperiksa=rs.antrean.sedang_diperiksa())

    @app.route("/pemeriksaan/<id_k>")
    def detail_pemeriksaan(id_k):
        k = rs.antrean.cari(id_k)
        if k is None:
            flash("Kunjungan tidak ditemukan.", "err")
            return redirect(url_for("pemeriksaan"))
        return tampil("detail_pemeriksaan.html", f"Pemeriksaan {k.id}", k=k,
                      katalog=rs.layanan.katalog, total=rs.layanan.hitung_total_biaya(k))

    @app.route("/pemeriksaan/<id_k>/tindakan", methods=["POST"])
    def tambah_tindakan(id_k):
        return coba(lambda: rs.catat_tindakan(id_k, request.form["indeks"]),
                    lambda t: f"Tindakan dicatat: {t.nama_tindakan}.",
                    "detail_pemeriksaan", id_k=id_k)

    @app.route("/pemeriksaan/<id_k>/selesai", methods=["POST"])
    def selesai(id_k):
        # [B-01] dulu: rs.antrean.cari(id_k).status -> AttributeError (HTTP 500) bila ID tidak ada
        try:
            total = rs.selesaikan(id_k, request.form["diagnosis"])
        except ValueError as e:
            flash(str(e), "err")
            ada = rs.antrean.cari(id_k) is not None
            return redirect(url_for("detail_pemeriksaan", id_k=id_k) if ada
                            else url_for("pemeriksaan"))
        flash(f"Kunjungan selesai. Total biaya {rupiah(total)}.", "ok")
        return redirect(url_for("riwayat"))

    @app.route("/riwayat")
    def riwayat():
        return tampil("riwayat.html", "Riwayat Kunjungan", riwayat=rs.antrean.riwayat())

    app.rs = rs
    return app


if __name__ == "__main__":
    buat_app().run(debug=True)
