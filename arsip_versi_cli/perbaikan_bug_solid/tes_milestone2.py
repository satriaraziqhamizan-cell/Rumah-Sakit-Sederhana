"""Pengujian Milestone 2 - 13 skenario unittest (T01-T13) untuk laporan.
Jalankan: python -m unittest tes_milestone2 -v"""
import os
import tempfile
import unittest

from anggota1_pasien import ManajerPasien, PasienAnak, PasienDewasa, buat_pasien
from anggota2_kunjungan_antrean import Antrean, Kunjungan
from anggota3_tindakan_biaya import LayananPemeriksaan, Tindakan
from anggota4_sistem import RumahSakit


def siapkan():
    """Pasien Andi (Hijau) dan Sari (Merah) sudah masuk antrean."""
    rs = RumahSakit(os.path.join(tempfile.mkdtemp(), "uji.json"))
    rs.registrasi("Andi", 25, "L")
    rs.registrasi("Sari", 8, "P")
    rs.daftar_igd("RM-0001", "Demam tinggi", 3)
    rs.daftar_igd("RM-0002", "Patah tulang", 1)
    return rs


class TesMilestone2(unittest.TestCase):
    def test_T01_registrasi_valid(self):
        p = ManajerPasien().registrasi("andi", 25, "L")
        self.assertEqual((p.no_rm, p.nama), ("RM-0001", "Andi"))

    def test_T02_umur_di_luar_batas(self):
        with self.assertRaisesRegex(ValueError, "antara 0 - 120"):
            ManajerPasien().registrasi("Budi", 150, "L")

    def test_T03_polimorfisme_kategori(self):
        anak, dewasa = buat_pasien("RM-0001", "Sari", 8, "P"), buat_pasien("RM-0002", "Andi", 25, "L")
        self.assertIsInstance(anak, PasienAnak)
        self.assertIsInstance(dewasa, PasienDewasa)
        self.assertNotEqual(anak.tampilkan_kategori(), dewasa.tampilkan_kategori())

    def test_T04_pasien_ganda_ditolak(self):
        m = ManajerPasien()
        m.registrasi("Andi", 25, "L")
        with self.assertRaisesRegex(ValueError, "RM-0001"):
            m.registrasi("Andi", 25, "L")

    def test_T05_urutan_antrean_prioritas(self):
        rs = siapkan()
        self.assertEqual(rs.panggil_berikutnya().id, "KJ-0002")     # Sari (Merah) lebih dulu

    def test_T06_antrean_kosong(self):
        with self.assertRaisesRegex(ValueError, "Antrean kosong"):
            Antrean().panggil_berikutnya()

    def test_T07_kunjungan_aktif_ganda_ditolak(self):
        rs = siapkan()
        with self.assertRaisesRegex(ValueError, "kunjungan aktif"):
            rs.daftar_igd("RM-0001", "Pusing", 2)

    def test_T08_tindakan_hanya_saat_diperiksa(self):
        rs = siapkan()
        with self.assertRaises(ValueError):
            rs.catat_tindakan("KJ-0002", 0)                          # masih MENUNGGU

    def test_T09_selesai_tanpa_tindakan_ditolak(self):
        rs = siapkan()
        rs.panggil_berikutnya()
        with self.assertRaisesRegex(ValueError, "minimal 1 tindakan"):
            rs.selesaikan("KJ-0002", "Fraktur")

    def test_T10_total_biaya(self):
        rs = siapkan()
        rs.panggil_berikutnya()
        rs.catat_tindakan("KJ-0002", 0)
        rs.catat_tindakan("KJ-0002", 2)
        self.assertEqual(rs.selesaikan("KJ-0002", "Fraktur ringan"), 125000)

    def test_T11_penyimpanan_json(self):
        berkas = os.path.join(tempfile.mkdtemp(), "uji.json")
        rs = RumahSakit(berkas)
        rs.registrasi("Sari", 8, "P")
        rs.daftar_igd("RM-0001", "Patah", 1)
        rs.panggil_berikutnya()
        rs.catat_tindakan("KJ-0001", 0)
        rs.selesaikan("KJ-0001", "Fraktur")
        self.assertEqual(RumahSakit(berkas).laporan(), rs.laporan())

    def test_T12_biaya_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            Tindakan("Infus", -5000)

    def test_T13_ubah_pasien_mengubah_kategori(self):
        m = ManajerPasien()
        m.registrasi("Sari", 8, "P")
        self.assertIsInstance(m.ubah("RM-0001", umur=20), PasienDewasa)


if __name__ == "__main__":
    unittest.main()
