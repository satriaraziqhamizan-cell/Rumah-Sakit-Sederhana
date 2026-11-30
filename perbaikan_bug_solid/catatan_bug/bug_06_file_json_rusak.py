"""
BUG B-06 - File data_igd.json rusak / tidak lengkap membuat program mati tanpa pesan jelas
-----------------------------------------------------------------------------------------
KAMI MENEMUKAN: dua keadaan nyata - (a) file terpotong karena program/komputer mati saat
menulis, (b) file diedit tangan dan kunci "kunjungan" terhapus. Hasilnya traceback mentah
(JSONDecodeError / KeyError) sehingga pengguna tidak tahu harus berbuat apa.
PENYEBAB : PenyimpananJSON.muat() langsung json.load() tanpa penanganan; simpan() menulis
           langsung ke file utama sehingga bisa terpotong bila terhenti di tengah.
PERBAIKAN: - simpan() menulis ke file .tmp lalu os.replace() (atomik)
           - muat(): JSON tidak valid -> DataRusakError dengan pesan jelas;
             kunci yang hilang dianggap kosong.
"""
from _umum import berkas_sementara, selesai
from anggota4_sistem import RumahSakit

masalah = []

a = berkas_sementara()
open(a, "w").write('{"pasien": [')                       # (a) terpotong
try:
    RumahSakit(a)
    masalah.append("file terpotong: tidak ada error sama sekali")
except Exception as e:
    if type(e).__name__ != "DataRusakError":
        masalah.append(f"file terpotong -> {type(e).__name__} (pesan tidak ramah)")

b = berkas_sementara()
open(b, "w").write('{"pasien": []}')                     # (b) kunci 'kunjungan' hilang
try:
    RumahSakit(b)
except Exception as e:
    masalah.append(f"kunci hilang -> {type(e).__name__}: {e}")

selesai(bool(masalah), "; ".join(masalah) if masalah else "file rusak ditangani dengan pesan jelas")
