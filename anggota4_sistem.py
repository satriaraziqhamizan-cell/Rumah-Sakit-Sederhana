"""
=====================================================================
MODUL ANGGOTA 4 - SISTEM DAN INTEGRASI (TAHAP MINGGU 14: TANPA TAMPILAN)
=====================================================================
  - PenyimpananJSON : simpan & baca data ke file JSON
  - RumahSakit      : pengendali utama, menggabungkan modul Anggota 1-3
Tampilan Flask baru ditambahkan di minggu 15.
Jalankan lewat:  python main_cli.py
"""
import json
import os


from anggota1_pasien import ManajerPasien, buat_pasien
from anggota2_kunjungan_antrean import PRIORITAS, Antrean, Kunjungan
from anggota3_tindakan_biaya import LayananPemeriksaan


class PenyimpananJSON:
    """Membaca dan menulis data sistem ke file JSON."""

    def __init__(self, nama_file="data_igd.json"):
        self.nama_file = nama_file

    def simpan(self, data):
        with open(self.nama_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def muat(self):
        if not os.path.exists(self.nama_file):
            return {"pasien": [], "kunjungan": []}
        with open(self.nama_file, "r", encoding="utf-8") as f:
            return json.load(f)


class RumahSakit:
    """Pengendali utama sistem IGD: menghubungkan semua objek."""

    def __init__(self, nama_file="data_igd.json"):
        self.pasien = ManajerPasien()
        self.antrean = Antrean()
        self.layanan = LayananPemeriksaan()
        self.penyimpanan = PenyimpananJSON(nama_file)
        self.muat()

    # ---------- daftar_pasien & daftar_kunjungan (sesuai rancangan) ----------
    @property
    def daftar_pasien(self):
        return self.pasien.daftar_pasien

    @property
    def daftar_kunjungan(self):
        return self.antrean.daftar_kunjungan

    # ---------- fitur utama ----------
    def registrasi(self, nama, umur, jenis_kelamin):
        p = self.pasien.registrasi(nama, umur, jenis_kelamin)
        self.simpan()
        return p

    def cari_pasien(self, kata_kunci=""):
        return self.pasien.cari(kata_kunci)

    def daftar_igd(self, no_rm, keluhan, prioritas):
        pasien = self.pasien.get(no_rm)
        if pasien is None:
            raise ValueError("Pasien belum terdaftar.")
        k = self.antrean.buat_kunjungan(pasien, keluhan, prioritas)
        self.simpan()
        return k

    def panggil_berikutnya(self):
        k = self.antrean.panggil_berikutnya()
        self.simpan()
        return k

    def catat_tindakan(self, id_kunjungan, indeks_katalog):
        k = self._ambil_kunjungan(id_kunjungan)
        tindakan = self.layanan.ambil_dari_katalog(indeks_katalog)
        self.layanan.catat_tindakan(k, tindakan)
        self.simpan()
        return tindakan

    def selesaikan(self, id_kunjungan, diagnosis):
        k = self._ambil_kunjungan(id_kunjungan)
        total = self.layanan.selesaikan_kunjungan(k, diagnosis)
        self.simpan()
        return total

    def laporan(self):
        riwayat = self.antrean.riwayat()
        return {
            "total_pasien": len(self.daftar_pasien),
            "menunggu": len(self.antrean.tampilkan_antrean()),
            "diperiksa": len(self.antrean.sedang_diperiksa()),
            "selesai": len(riwayat),
            "total_biaya": sum(k.total_biaya for k in riwayat),
        }

    def _ambil_kunjungan(self, id_kunjungan):
        k = self.antrean.cari(id_kunjungan)
        if k is None:
            raise ValueError("Kunjungan tidak ditemukan.")
        return k

    # ---------- penyimpanan ----------
    def simpan(self):
        self.penyimpanan.simpan({
            "pasien": [p.to_dict() for p in self.daftar_pasien],
            "kunjungan": [k.to_dict() for k in self.daftar_kunjungan],
        })

    def muat(self):
        data = self.penyimpanan.muat()
        self.pasien.daftar_pasien = [buat_pasien(**d) for d in data["pasien"]]
        self.antrean.daftar_kunjungan = []
        for d in data["kunjungan"]:
            pasien = self.pasien.get(d["no_rm"])
            if pasien is not None:
                self.antrean.tambah(Kunjungan.from_dict(d, pasien))
