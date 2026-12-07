"""
BUG B-05 - Nomor tindakan negatif diterima (-1 = tindakan terakhir)
------------------------------------------------------------------
KAMI MENEMUKAN: pada menu catat tindakan, mengetik "-1" mencatat "Rontgen" (Rp200.000)
padahal -1 bukan nomor tindakan yang valid. Berpotensi salah ketik yang menambah biaya.
PENYEBAB : self.katalog[int(indeks)] - Python membolehkan indeks negatif, sehingga IndexError
           tidak muncul.
PERBAIKAN: ambil_dari_katalog() memeriksa 0 <= indeks < len(katalog).
"""
from _umum import selesai
from anggota3_tindakan_biaya import LayananPemeriksaan

try:
    t = LayananPemeriksaan().ambil_dari_katalog(-1)
    selesai(True, f"indeks -1 diterima -> {t.nama_tindakan}")
except ValueError as e:
    selesai(False, f"ditolak: {e}")
