"""Demo & tes minggu 13 - Kunjungan, Antrean, Tindakan (Anggota 2 & 3)."""
from anggota1_pasien import ManajerPasien
from anggota2_kunjungan_antrean import Antrean, Kunjungan
from anggota3_tindakan_biaya import LayananPemeriksaan

pasien = ManajerPasien()
a = pasien.registrasi("Andi", 25, "L")
b = pasien.registrasi("Sari", 8, "P")
antrean, layanan = Antrean(), LayananPemeriksaan()

antrean.buat_kunjungan(a, "Demam tinggi", 3)
antrean.buat_kunjungan(b, "Patah tulang", 1)
for k in antrean.tampilkan_antrean():
    print(k.tampilkan_kunjungan())

dipanggil = antrean.panggil_berikutnya()
assert dipanggil.pasien.nama == "Sari"                 # prioritas Merah lebih dulu
layanan.catat_tindakan(dipanggil, layanan.ambil_dari_katalog(0))
layanan.catat_tindakan(dipanggil, layanan.ambil_dari_katalog(2))
total = layanan.selesaikan_kunjungan(dipanggil, "Fraktur ringan")
assert total == 125000 and dipanggil.status == Kunjungan.SELESAI

try:
    antrean.buat_kunjungan(a, "Keluhan lagi", 2)       # masih punya kunjungan aktif
    raise SystemExit("Seharusnya ditolak")
except ValueError as e:
    print("Ditolak:", e)
print("MINGGU 13: SEMUA TES LULUS")
