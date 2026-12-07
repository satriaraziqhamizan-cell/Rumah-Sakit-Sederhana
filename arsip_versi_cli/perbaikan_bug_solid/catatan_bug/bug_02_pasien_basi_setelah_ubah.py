"""
BUG B-02 - Kunjungan masih memegang data pasien LAMA setelah data pasien diubah
------------------------------------------------------------------------------
KAMI MENEMUKAN: pasien "Andi" sudah punya kunjungan. Nama diubah jadi "Budi" lewat menu
Ubah, tetapi antrean/pemeriksaan/riwayat tetap menampilkan "Andi" sampai program dijalankan
ulang (setelah muat dari JSON baru benar).
PENYEBAB : ManajerPasien.ubah() sengaja MEMBUAT OBJEK BARU (supaya kategori Anak/Dewasa
           ikut berubah). Kunjungan.pasien masih menunjuk objek yang lama.
PERBAIKAN: RumahSakit.ubah_pasien() mengarahkan ulang Kunjungan.pasien ke objek baru,
           dan route Flask "ubah" memakai method itu.
"""
from _umum import berkas_sementara, selesai
from anggota4_sistem import RumahSakit

rs = RumahSakit(berkas_sementara())
rs.registrasi("Andi", 25, "L")
k = rs.daftar_igd("RM-0001", "Demam", 3)
if hasattr(rs, "ubah_pasien"):
    rs.ubah_pasien("RM-0001", nama="Budi")
else:                                           # cara lama (kode minggu 16)
    rs.pasien.ubah("RM-0001", nama="Budi")
selesai(k.pasien.nama != "Budi", f"nama di kunjungan = {k.pasien.nama!r}, di data pasien = 'Budi'")
