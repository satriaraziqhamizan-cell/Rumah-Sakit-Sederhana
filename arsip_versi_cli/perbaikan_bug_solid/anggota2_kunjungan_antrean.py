"""
=====================================================================
MODUL ANGGOTA 2 - KUNJUNGAN DAN ANTREAN IGD
=====================================================================
Tanggung jawab:
  - Class Kunjungan: keluhan, prioritas, status, tindakan yang diterima
  - Class Antrean : nomor antrean, urutan berdasarkan prioritas,
                    memanggil pasien berikutnya

Konsep OOP di modul ini:
  - Relasi antarobjek : Kunjungan MEMILIKI 1 Pasien (Anggota 1)
                        Kunjungan MEMILIKI banyak Tindakan (Anggota 3)
                        Antrean MENGELOLA banyak Kunjungan
  - Encapsulation     : status bersifat private; hanya berubah lewat
                        method panggil() dan selesaikan()

Catatan: prioritas hanya SIMULASI pembelajaran, bukan penilaian medis asli.
"""
from datetime import datetime

from anggota3_tindakan_biaya import Tindakan

PRIORITAS = {
    1: "Merah (Gawat Darurat)",
    2: "Kuning (Mendesak)",
    3: "Hijau (Tidak Mendesak)",
}


class Kunjungan:
    MENUNGGU = "MENUNGGU"
    DIPERIKSA = "DIPERIKSA"
    SELESAI = "SELESAI"

    def __init__(self, id_kunjungan, pasien, keluhan, prioritas,
                 nomor_antrean=0, waktu_daftar=None):
        keluhan = str(keluhan).strip()
        if not keluhan:
            raise ValueError("Keluhan tidak boleh kosong.")
        try:
            prioritas = int(prioritas)
        except (TypeError, ValueError):
            raise ValueError("Prioritas tidak valid.")
        if prioritas not in PRIORITAS:
            raise ValueError("Prioritas harus 1 (Merah), 2 (Kuning), atau 3 (Hijau).")

        self.id = id_kunjungan
        self.pasien = pasien                       # objek Pasien
        self.keluhan = keluhan
        self.prioritas = prioritas
        self.nomor_antrean = nomor_antrean
        self.waktu_daftar = waktu_daftar or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.__status = Kunjungan.MENUNGGU          # private
        self.__tindakan = []                        # list objek Tindakan
        self.diagnosis = ""
        self.total_biaya = 0

    # ---------- Encapsulation ----------
    @property
    def status(self):
        return self.__status

    @property
    def tindakan(self):
        return list(self.__tindakan)               # salinan: list asli aman

    @property
    def label_prioritas(self):
        return PRIORITAS[self.prioritas]

    # ---------- Method perubahan status ----------
    def panggil(self):
        if self.__status != Kunjungan.MENUNGGU:
            raise ValueError("Hanya pasien berstatus MENUNGGU yang bisa dipanggil.")
        self.__status = Kunjungan.DIPERIKSA

    def tambah_tindakan(self, tindakan):
        if not isinstance(tindakan, Tindakan):
            raise ValueError("Data tindakan tidak valid.")
        self.__tindakan.append(tindakan)

    def selesaikan(self, diagnosis, total_biaya):
        if self.__status != Kunjungan.DIPERIKSA:
            raise ValueError("Kunjungan harus berstatus DIPERIKSA untuk diselesaikan.")
        self.diagnosis = str(diagnosis).strip() or "-"
        self.total_biaya = total_biaya
        self.__status = Kunjungan.SELESAI

    def tampilkan_kunjungan(self):
        return (f"{self.id} | Antrean #{self.nomor_antrean} | {self.pasien.nama} | "
                f"{self.label_prioritas} | {self.status}")

    # ---------- Penyimpanan ----------
    def to_dict(self):
        return {
            "id": self.id, "no_rm": self.pasien.no_rm, "keluhan": self.keluhan,
            "prioritas": self.prioritas, "nomor_antrean": self.nomor_antrean,
            "waktu_daftar": self.waktu_daftar, "status": self.status,
            "diagnosis": self.diagnosis, "total_biaya": self.total_biaya,
            "tindakan": [t.to_dict() for t in self.__tindakan],
        }

    @classmethod
    def from_dict(cls, data, pasien):
        k = cls(data["id"], pasien, data["keluhan"], data["prioritas"],
                data["nomor_antrean"], data["waktu_daftar"])
        if data["status"] not in (cls.MENUNGGU, cls.DIPERIKSA, cls.SELESAI):
            raise ValueError(f"Status kunjungan tidak dikenal: {data['status']}")
        k.__status = data["status"]
        k.__tindakan = [Tindakan.from_dict(t) for t in data.get("tindakan", [])]
        k.diagnosis = data.get("diagnosis", "")
        k.total_biaya = data.get("total_biaya", 0)
        return k


class Antrean:
    """Mengatur urutan pasien: prioritas lebih gawat dulu, lalu urutan datang."""

    def __init__(self):
        self.daftar_kunjungan = []                 # semua kunjungan (list)

    def buat_id(self):
        # [B-07] dulu len()+1: bisa kembar dengan ID yang sudah ada bila ada data yang terbuang
        angka = [int(k.id.split("-")[1]) for k in self.daftar_kunjungan]
        return f"KJ-{max(angka, default=0) + 1:04d}"

    def _nomor_antrean_berikutnya(self):
        return max((k.nomor_antrean for k in self.daftar_kunjungan), default=0) + 1

    def buat_kunjungan(self, pasien, keluhan, prioritas):
        """Membuat objek Kunjungan baru lalu memasukkannya ke antrean."""
        for k in self.daftar_kunjungan:
            if k.pasien.no_rm == pasien.no_rm and k.status != Kunjungan.SELESAI:
                raise ValueError("Pasien ini masih punya kunjungan aktif.")
        kunjungan = Kunjungan(self.buat_id(), pasien, keluhan, prioritas,
                              self._nomor_antrean_berikutnya())
        self.tambah(kunjungan)
        return kunjungan

    def tambah(self, kunjungan):
        self.daftar_kunjungan.append(kunjungan)

    def tampilkan_antrean(self):
        """Kunjungan MENUNGGU, urut prioritas lalu nomor antrean."""
        menunggu = [k for k in self.daftar_kunjungan if k.status == Kunjungan.MENUNGGU]
        return sorted(menunggu, key=lambda k: (k.prioritas, k.nomor_antrean))

    def panggil_berikutnya(self):
        antrean = self.tampilkan_antrean()
        if not antrean:
            raise ValueError("Antrean kosong.")
        berikutnya = antrean[0]
        berikutnya.panggil()
        return berikutnya

    def sedang_diperiksa(self):
        return [k for k in self.daftar_kunjungan if k.status == Kunjungan.DIPERIKSA]

    def riwayat(self):
        return [k for k in self.daftar_kunjungan if k.status == Kunjungan.SELESAI]

    def cari(self, id_kunjungan):
        for k in self.daftar_kunjungan:
            if k.id == id_kunjungan:
                return k
        return None
