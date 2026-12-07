"""
KUNJUNGAN - kelas OOP untuk satu kunjungan IGD.

OOP:
  Relasi antarobjek : Kunjungan MEMILIKI satu objek Pasien
  Encapsulation     : status private, hanya berubah lewat panggil() / selesaikan()

SOLID di file ini:
  S : Kunjungan hanya mengurus data & alur status kunjungannya sendiri
"""
from datetime import datetime

PRIORITAS = {
    1: "Merah (Gawat Darurat)",
    2: "Kuning (Mendesak)",
    3: "Hijau (Tidak Mendesak)",
}


class Kunjungan:
    """Satu kunjungan IGD. MEMILIKI satu objek Pasien (relasi antarobjek)."""

    MENUNGGU = "MENUNGGU"
    DIPERIKSA = "DIPERIKSA"
    SELESAI = "SELESAI"
    STATUS_VALID = (MENUNGGU, DIPERIKSA, SELESAI)

    def __init__(self, pasien, keluhan, prioritas, id=None, nomor_antrean=0,
                 status=MENUNGGU, diagnosis="", waktu_daftar=None):
        if status not in self.STATUS_VALID:
            raise ValueError(f"Status tidak dikenal: {status}")
        self.id = id
        self.pasien = pasien
        self.nomor_antrean = nomor_antrean
        self.diagnosis = diagnosis
        self.waktu_daftar = waktu_daftar or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.__keluhan = ""
        self.__prioritas = 3
        self.__status = status          # private: hanya berubah lewat panggil()/selesaikan()
        self.keluhan = keluhan
        self.prioritas = prioritas

    # ---------- Encapsulation ----------
    @property
    def status(self):
        return self.__status

    @property
    def keluhan(self):
        return self.__keluhan

    @keluhan.setter
    def keluhan(self, nilai):
        nilai = str(nilai).strip()
        if not nilai:
            raise ValueError("Keluhan tidak boleh kosong.")
        self.__keluhan = nilai

    @property
    def prioritas(self):
        return self.__prioritas

    @prioritas.setter
    def prioritas(self, nilai):
        try:
            nilai = int(nilai)
        except (TypeError, ValueError):
            raise ValueError("Prioritas tidak valid.")
        if nilai not in PRIORITAS:
            raise ValueError("Prioritas harus 1 (Merah), 2 (Kuning), atau 3 (Hijau).")
        self.__prioritas = nilai

    @property
    def label_prioritas(self):
        return PRIORITAS[self.__prioritas]

    # ---------- Perubahan status (aturan alur ada di sini) ----------
    def ubah(self, keluhan, prioritas):
        if self.__status != Kunjungan.MENUNGGU:
            raise ValueError("Kunjungan hanya bisa diubah saat masih MENUNGGU.")
        self.keluhan = keluhan
        self.prioritas = prioritas

    def panggil(self):
        if self.__status != Kunjungan.MENUNGGU:
            raise ValueError("Hanya pasien berstatus MENUNGGU yang bisa dipanggil.")
        self.__status = Kunjungan.DIPERIKSA

    def selesaikan(self, diagnosis):
        if self.__status != Kunjungan.DIPERIKSA:
            raise ValueError("Kunjungan harus berstatus DIPERIKSA untuk diselesaikan.")
        self.diagnosis = str(diagnosis).strip() or "-"
        self.__status = Kunjungan.SELESAI
