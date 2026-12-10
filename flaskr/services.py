"""
SERVICE - aturan antrean IGD (logika bisnis).

SOLID di file ini:
  S : AntreanService hanya mengurus aturan antrean. Tidak ada SQL, tidak ada HTML.
  D : menerima pembaca & penulis lewat constructor (injeksi). Tidak membuat
      repository sendiri, tidak mengimpor sqlite3 atau Flask.
  I : hanya memakai method yang dibutuhkan dari kontrak yang kecil.
"""
from .kunjungan import Kunjungan
from .pasien import buat_pasien


class AntreanService:
    def __init__(self, pembaca, penulis):
        self.pembaca = pembaca
        self.penulis = penulis


    def ambil(self, id_kunjungan):
        k = self.pembaca.ambil(id_kunjungan)
        if k is None:
            raise ValueError("Kunjungan tidak ditemukan.")
        return k

    def antrean(self):
        """Yang MENUNGGU: prioritas paling gawat dulu, lalu nomor antrean."""
        menunggu = [k for k in self.pembaca.semua() if k.status == Kunjungan.MENUNGGU]
        return sorted(menunggu, key=lambda k: (k.prioritas, k.nomor_antrean))

    def sedang_diperiksa(self):
        return [k for k in self.pembaca.semua() if k.status == Kunjungan.DIPERIKSA]

    def riwayat(self):
        return [k for k in self.pembaca.semua() if k.status == Kunjungan.SELESAI]


    def daftar_igd(self, nama, umur, jenis_kelamin, keluhan, prioritas):
        pasien = buat_pasien(nama, umur, jenis_kelamin)
        semua = self.pembaca.semua()
        for k in semua:
            if k.pasien.sama_dengan(pasien):
                if k.status != Kunjungan.SELESAI:
                    raise ValueError("Pasien ini masih punya kunjungan aktif.")
                pasien = k.pasien
        nomor = max((k.nomor_antrean for k in semua), default=0) + 1
        kunjungan = Kunjungan(pasien, keluhan, prioritas, nomor_antrean=nomor)
        self.penulis.tambah(kunjungan)
        return kunjungan

    def ubah(self, id_kunjungan, nama, umur, jenis_kelamin, keluhan, prioritas):
        k = self.ambil(id_kunjungan)
        if k.status != Kunjungan.MENUNGGU:
            raise ValueError("Kunjungan hanya bisa diubah saat masih MENUNGGU.")

        baru = buat_pasien(nama, umur, jenis_kelamin, id=k.pasien.id)
        for lain in self.pembaca.semua():
            if lain.pasien.id != baru.id and lain.pasien.sama_dengan(baru):
                raise ValueError("Data pasien sama dengan pasien lain yang sudah terdaftar.")
        k.ubah(keluhan, prioritas)
        k.pasien = baru
        self.penulis.perbarui(k)
        return k

    def panggil_berikutnya(self):
        antrean = self.antrean()
        if not antrean:
            raise ValueError("Antrean kosong.")
        k = antrean[0]
        k.panggil()
        self.penulis.perbarui(k)
        return k

    def selesaikan(self, id_kunjungan, diagnosis):
        k = self.ambil(id_kunjungan)
        k.selesaikan(diagnosis)
        self.penulis.perbarui(k)
        return k

    def ringkasan(self):
        """Jumlah kunjungan per status (untuk kartu ringkasan di halaman utama)."""
        semua = self.pembaca.semua()
        return {
            "menunggu": sum(1 for k in semua if k.status == Kunjungan.MENUNGGU),
            "diperiksa": sum(1 for k in semua if k.status == Kunjungan.DIPERIKSA),
            "selesai": sum(1 for k in semua if k.status == Kunjungan.SELESAI)
        }