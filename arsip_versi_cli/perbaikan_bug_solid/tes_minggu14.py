"""Tes minggu 14 - integrasi RumahSakit + penyimpanan JSON."""
import os, tempfile
from anggota4_sistem import RumahSakit

berkas = os.path.join(tempfile.mkdtemp(), "uji.json")
rs = RumahSakit(berkas)
rs.registrasi("Andi", 25, "L")
rs.registrasi("Sari", 8, "P")
rs.daftar_igd("RM-0001", "Sesak napas", 3)
rs.daftar_igd("RM-0002", "Patah tulang", 1)
assert rs.panggil_berikutnya().pasien.nama == "Sari"
rs.catat_tindakan("KJ-0002", 0)
rs.catat_tindakan("KJ-0002", 2)
assert rs.selesaikan("KJ-0002", "Fraktur ringan") == 125000

rs2 = RumahSakit(berkas)                      # baca ulang dari file JSON
assert rs2.laporan() == rs.laporan(), rs2.laporan()
print(rs2.laporan())
print("MINGGU 14: SEMUA TES LULUS")
