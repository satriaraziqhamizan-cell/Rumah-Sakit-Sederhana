"""
BUG B-04 - Ubah data pasien bisa menghasilkan dua pasien yang identik
--------------------------------------------------------------------
KAMI MENEMUKAN: registrasi menolak "Andi 25 L" yang kedua, tetapi bila "Budi 30 L" diubah
menjadi "Andi 25 L" lewat menu Ubah, sistem menerimanya. Terdapat dua pasien kembar (RM berbeda).
PENYEBAB : pemeriksaan data ganda hanya ada di registrasi(), tidak di ubah().
PERBAIKAN: pemeriksaan dipindah ke _cek_duplikat() dan dipakai oleh registrasi() maupun ubah()
           (pasien yang sedang diubah dikecualikan dari pemeriksaan).
"""
from _umum import selesai
from anggota1_pasien import ManajerPasien

m = ManajerPasien()
m.registrasi("Andi", 25, "L")
m.registrasi("Budi", 30, "L")
try:
    m.ubah("RM-0002", nama="Andi", umur=25)
    selesai(True, "Budi berhasil diubah menjadi duplikat 'Andi 25 L'")
except ValueError as e:
    selesai(False, f"ditolak: {e}")
