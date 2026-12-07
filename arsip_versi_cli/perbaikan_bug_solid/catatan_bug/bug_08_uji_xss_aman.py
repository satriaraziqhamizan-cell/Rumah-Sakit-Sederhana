"""
CATATAN B-08 (BUKAN BUG) - Uji keamanan: input berisi HTML tidak dieksekusi
--------------------------------------------------------------------------
KAMI MENGUJI: nama pasien "<script>alert(1)</script>" dan keluhan berisi tag HTML.
HASIL    : Jinja2 melakukan autoescape pada template .html, jadi tag tampil sebagai teks
           (&lt;script&gt;...). Tidak ada perubahan kode. Dicatat agar jelas sudah diperiksa.
"""
from _umum import berkas_sementara, selesai
from anggota4_sistem import buat_app

app = buat_app(berkas_sementara())
app.rs.registrasi("<script>alert(1)</script>", 20, "L")
html = app.test_client().get("/pasien").get_data(as_text=True)
selesai("<script>alert(1)" in html.lower().replace("&lt;", "<") and "<script>alert" in html.lower(),
        "tag <script> pada nama pasien " + ("TIDAK di-escape" if "<script>alert" in html.lower() else "di-escape (aman)"))
