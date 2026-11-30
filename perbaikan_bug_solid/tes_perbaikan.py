"""Tes perbaikan - perbaikan bug (B-01..B-07) dan penerapan SOLID.
Jalankan juga tes lama (demo_minggu12, demo_minggu13, tes_minggu14, tes_minggu15): semuanya tetap lulus."""
import logging
import os
import tempfile

from anggota1_pasien import (ManajerPasien, Pasien, PasienAnak, PasienDewasa,
                             buat_pasien, daftarkan_kategori)
from anggota4_sistem import (DataRusakError, Penyimpanan, PenyimpananJSON,
                             PenyimpananMemori, RumahSakit)
from anggota4_tampilan import buat_app

logging.disable(logging.CRITICAL)
tmp = tempfile.mkdtemp()
berkas = lambda n: os.path.join(tmp, n)


def harus_ditolak(fungsi, *args, **kw):
    try:
        fungsi(*args, **kw)
    except ValueError as e:
        return str(e)
    raise AssertionError("Seharusnya ditolak")


# ---- LSP: subclass tetap menaati janji kategorinya ----
anak = buat_pasien("RM-0001", "Sari", 8, "P")
harus_ditolak(anak.ubah_data, umur=40)                         # B-03
assert anak.umur == 8
dewasa = buat_pasien("RM-0002", "Andi", 25, "L")
harus_ditolak(dewasa.ubah_data, umur=5)
dewasa.ubah_data(umur=60)                                      # tetap dewasa: sah
for p in (anak, dewasa):                                       # substitusi aman lewat tipe induk
    assert isinstance(p, Pasien) and p.tampilkan_data().startswith("[RM-")

# ---- OCP: kategori baru tanpa mengubah buat_pasien() ----
class PasienLansia(PasienDewasa):
    URUTAN = 2
    @classmethod
    def berlaku_untuk(cls, umur):
        return umur >= 60
    def tampilkan_kategori(self):
        return "Pasien Lansia (perlu pendamping)"

daftarkan_kategori(PasienLansia)
assert isinstance(buat_pasien("RM-0003", "Hasan", 70, "L"), PasienLansia)
assert type(buat_pasien("RM-0004", "Dina", 30, "P")) is PasienDewasa   # perilaku lama tidak berubah

# ---- B-04 duplikat saat ubah ----
m = ManajerPasien(); m.registrasi("Andi", 25, "L"); m.registrasi("Budi", 30, "L")
harus_ditolak(m.ubah, "RM-0002", nama="Andi", umur=25)
m.ubah("RM-0001", umur=26)                                     # mengubah diri sendiri: boleh

# ---- B-02 + DIP: RumahSakit memakai Penyimpanan apa pun ----
mem = PenyimpananMemori()
assert isinstance(mem, Penyimpanan) and isinstance(PenyimpananJSON(berkas("x.json")), Penyimpanan)
rs = RumahSakit(penyimpanan=mem)                               # tanpa file sama sekali
rs.registrasi("Andi", 25, "L")
k = rs.daftar_igd("RM-0001", "Demam", 3)
rs.ubah_pasien("RM-0001", nama="Budi", umur=10)
assert k.pasien.nama == "Budi" and k.pasien.tampilkan_kategori().startswith("Pasien Anak")
assert RumahSakit(penyimpanan=mem).daftar_kunjungan[0].pasien.nama == "Budi"   # tersimpan & terbaca ulang

# ---- B-05 ----
for salah in (-1, 99, "abc", None):
    harus_ditolak(rs.layanan.ambil_dari_katalog, salah)

# ---- B-06 JSON rusak + simpan atomik ----
rusak = berkas("rusak.json"); open(rusak, "w").write('{"pasien": [')
try:
    RumahSakit(rusak); raise AssertionError("Seharusnya DataRusakError")
except DataRusakError as e:
    assert "rusak" in str(e)
kosong = berkas("sebagian.json"); open(kosong, "w").write('{"pasien": []}')
assert RumahSakit(kosong).laporan()["total_pasien"] == 0
sah = berkas("sah.json"); r = RumahSakit(sah); r.registrasi("Andi", 25, "L")
assert os.path.exists(sah) and not os.path.exists(sah + ".tmp")

# ---- B-01 Flask: semua jalur gagal tidak boleh HTTP 500 ----
app = buat_app(berkas("web.json")); c = app.test_client()
c.post("/pasien/tambah", data=dict(nama="Andi", umur="25", jenis_kelamin="L"))
c.post("/igd/daftar", data=dict(no_rm="RM-0001", keluhan="Sesak", prioritas="3"))
c.post("/antrean/panggil")
for url, data in [("/pemeriksaan/KJ-9999/selesai", dict(diagnosis="x")),
                  ("/pemeriksaan/KJ-0001/selesai", dict(diagnosis="x")),     # tanpa tindakan
                  ("/pemeriksaan/KJ-9999/tindakan", dict(indeks="0")),
                  ("/pemeriksaan/KJ-0001/tindakan", dict(indeks="-1")),
                  ("/pasien/RM-9999/ubah", dict(nama="A", umur="1", jenis_kelamin="L")),
                  ("/pasien/tambah", dict(nama="X", umur="200", jenis_kelamin="L")),
                  ("/igd/daftar", dict(no_rm="RM-9999", keluhan="x", prioritas="1"))]:
    assert c.post(url, data=data).status_code == 302, url
for url in ["/pemeriksaan/KJ-9999", "/pasien/RM-9999/ubah"]:
    assert c.get(url).status_code == 302, url
assert app.rs.antrean.cari("KJ-0001").tindakan == []                          # -1 tidak mencatat apa pun
c.post("/pasien/RM-0001/ubah", data=dict(nama="Budi", umur="26", jenis_kelamin="L"))
assert app.rs.antrean.cari("KJ-0001").pasien.nama == "Budi"                   # B-02 lewat web

print("PERBAIKAN: SEMUA TES LULUS")
