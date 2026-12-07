"""Tes minggu 15 - semua halaman Flask & alur lengkap lewat web."""
import os, tempfile
from anggota4_sistem import buat_app

app = buat_app(os.path.join(tempfile.mkdtemp(), "uji.json"))
c = app.test_client()
c.post("/pasien/tambah", data=dict(nama="Andi", umur="25", jenis_kelamin="L"))
c.post("/pasien/tambah", data=dict(nama="Sari", umur="8", jenis_kelamin="P"))
c.post("/igd/daftar", data=dict(no_rm="RM-0001", keluhan="Sesak", prioritas="3"))
c.post("/igd/daftar", data=dict(no_rm="RM-0002", keluhan="Patah", prioritas="1"))
c.post("/antrean/panggil")
c.post("/pemeriksaan/KJ-0002/tindakan", data=dict(indeks="0"))
c.post("/pemeriksaan/KJ-0002/tindakan", data=dict(indeks="2"))
c.post("/pemeriksaan/KJ-0002/selesai", data=dict(diagnosis="Fraktur ringan"))
assert app.rs.laporan()["total_biaya"] == 125000
for url in ["/", "/pasien", "/igd/daftar", "/antrean", "/pemeriksaan", "/pemeriksaan/KJ-0001", "/riwayat"]:
    assert c.get(url).status_code == 200, url
print("MINGGU 15: SEMUA TES LULUS")
