"""
BUG B-01 - Server error (HTTP 500) saat menyelesaikan kunjungan dengan ID yang tidak ada
------------------------------------------------------------------------------------
KAMI MENEMUKAN: mengirim POST /pemeriksaan/KJ-9999/selesai (ID ngawur, mis. dari
URL yang diketik manual atau halaman lama) membuat Flask menampilkan "Internal Server Error".
PENYEBAB : route `selesai` memanggil rs.antrean.cari(id_k).status. cari() mengembalikan
           None untuk ID yang tidak ada, sehingga muncul AttributeError (bukan ValueError,
           jadi tidak ikut ditangkap oleh pembungkus coba()).
Tes minggu 15 tidak menangkapnya karena hanya menguji jalur yang berhasil.
PERBAIKAN: anggota4_tampilan.py - route `selesai` memakai try/except ValueError sendiri
           dan mengarahkan ke halaman Pemeriksaan dengan pesan "Kunjungan tidak ditemukan."
"""
import logging
from _umum import berkas_sementara, selesai
from anggota4_sistem import buat_app

logging.disable(logging.CRITICAL)                   # sembunyikan traceback Flask
app = buat_app(berkas_sementara())
kode = app.test_client().post("/pemeriksaan/KJ-9999/selesai", data={"diagnosis": "x"}).status_code
selesai(kode == 500, f"POST ID tidak ada -> HTTP {kode} (seharusnya 302 + pesan kesalahan)")
