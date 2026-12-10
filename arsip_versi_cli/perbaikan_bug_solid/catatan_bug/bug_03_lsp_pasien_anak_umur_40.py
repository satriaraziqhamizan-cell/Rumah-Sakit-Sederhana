"""
BUG B-03 (LSP) - PasienAnak bisa diubah menjadi berumur 40 tahun
-----------------------------------------------------------------
KAMI MENEMUKAN: Pasien.ubah_data(umur=40) pada objek PasienAnak diterima begitu saja.
Hasilnya objek bertipe PasienAnak, umur 40, kategori "Pasien Anak (perlu pendamping wali)".
PENYEBAB : PasienAnak menjanjikan "umur < 18" (itu arti kategorinya), tetapi setter umur
           milik class induk tidak tahu aturan itu. Subclass pun bisa dipakai di tempat
           class induk dengan cara yang membuatnya melanggar janji sendiri (kontrak/invarian
           rusak) - inilah yang dibahas di Pertemuan 11 dan 13 (LSP).
PERBAIKAN: setter umur memanggil berlaku_untuk(umur) milik tiap class. Bila di luar kategori
           -> ValueError, dan pengguna diarahkan memakai ManajerPasien.ubah() yang membuat
           objek baru dengan kategori yang tepat.
"""
from _umum import selesai
from anggota1_pasien import buat_pasien

anak = buat_pasien("RM-0001", "Sari", 8, "P")
try:
    anak.ubah_data(umur=40)
    selesai(True, f"{type(anak).__name__} umur {anak.umur} -> {anak.tampilkan_kategori()}")
except ValueError as e:
    selesai(False, f"ditolak: {e}")
