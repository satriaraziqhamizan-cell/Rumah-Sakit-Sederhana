"""
SISTEM INFORMASI PELAYANAN IGD SEDERHANA - VERSI LENGKAP (1 FILE)
Berbasis Python + OOP (Class, Encapsulation, Inheritance, Polymorphism)
Flask untuk tampilan, JSON untuk penyimpanan.

File ini adalah gabungan dari:
  Anggota 1 - Data Pasien
  Anggota 2 - Kunjungan & Antrean
  Anggota 3 - Pemeriksaan, Tindakan & Biaya
  Anggota 4 - RumahSakit, JSON, Flask, Integrasi
(Versi perbaikan: sudah memuat perbaikan bug B-01 s.d. B-07, lihat catatan_bug/)

Jalankan:  pip install flask  ->  python igd_full.py
"""
from abc import ABC, abstractmethod
from datetime import datetime
import json
import os
from flask import Flask, flash, redirect, render_template, request, url_for
from jinja2 import DictLoader


# =====================================================================
# MODUL ANGGOTA 1 - DATA PASIEN
# Tanggung jawab:
#   - Class Pasien (+ turunan PasienAnak, PasienDewasa)
#   - Class ManajerPasien: registrasi, cari, ubah, cegah data ganda
#
# Konsep OOP di modul ini:
#   - Class & Object   : Pasien dibuat menjadi objek (mis. pasien "Andi")
#   - Encapsulation    : atribut private (__no_rm, __nama, __umur, ...)
#                        diakses lewat property + validasi di setter
#   - Inheritance      : PasienAnak & PasienDewasa mewarisi Pasien
#   - Polymorphism     : tampilkan_kategori() beda isi di tiap turunan
#
# Kesepakatan tim: identitas pasien SELALU memakai nama atribut `no_rm`.
#
# PERUBAHAN PERBAIKAN BUG & SOLID (lihat catatan_bug/CATATAN_BUG.md):
#   - B-03 (LSP): setter umur kini menjaga aturan kategori tiap subclass
#   - B-04    : ubah() menolak data yang kembar dengan pasien lain
#   - OCP     : kategori pasien didaftarkan lewat daftarkan_kategori(),
#               buat_pasien() tidak perlu diedit saat ada kategori baru
# =====================================================================


class Pasien:
    """Class dasar yang menyimpan identitas pasien."""

    JENIS_VALID = ("L", "P")
    URUTAN = 0          # makin besar = makin spesifik, dipakai buat_pasien()

    @classmethod
    def berlaku_untuk(cls, umur):
        """Apakah class ini cocok untuk umur tertentu? Class dasar cocok untuk semua."""
        return True

    def __init__(self, no_rm, nama, umur, jenis_kelamin):
        self.__no_rm = no_rm          # private: tidak boleh diubah dari luar
        self.__nama = ""
        self.__umur = 0
        self.__jenis_kelamin = "L"
        # memakai setter agar langsung tervalidasi
        self.nama = nama
        self.umur = umur
        self.jenis_kelamin = jenis_kelamin

    # ---------- Encapsulation: property (getter & setter) ----------
    @property
    def no_rm(self):
        return self.__no_rm

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        nilai = str(nilai).strip()
        if len(nilai) < 2:
            raise ValueError("Nama pasien minimal 2 karakter.")
        self.__nama = nilai.title()

    @property
    def umur(self):
        return self.__umur

    @umur.setter
    def umur(self, nilai):
        try:
            nilai = int(nilai)
        except (TypeError, ValueError):
            raise ValueError("Umur harus berupa angka.")
        if not 0 <= nilai <= 120:
            raise ValueError("Umur harus antara 0 - 120 tahun.")
        # [B-03] Subclass hanya boleh menyimpan umur yang sesuai kategorinya.
        # Tanpa ini PasienAnak bisa berumur 40 (invarian subclass rusak = LSP dilanggar).
        if not self.berlaku_untuk(nilai):
            raise ValueError(
                f"Umur {nilai} tidak sesuai kategori '{self.tampilkan_kategori()}'. "
                "Gunakan ManajerPasien.ubah() agar kategori ikut menyesuaikan.")
        self.__umur = nilai

    @property
    def jenis_kelamin(self):
        return self.__jenis_kelamin

    @jenis_kelamin.setter
    def jenis_kelamin(self, nilai):
        nilai = str(nilai).strip().upper()
        if nilai not in self.JENIS_VALID:
            raise ValueError("Jenis kelamin harus 'L' atau 'P'.")
        self.__jenis_kelamin = nilai

    # ---------- Method ----------
    def validasi_data(self):
        """Memastikan semua data pasien valid. True jika valid."""
        if not self.__no_rm.startswith("RM-"):
            raise ValueError("Format nomor RM harus 'RM-0001'.")
        return True

    def ubah_data(self, nama=None, umur=None, jenis_kelamin=None):
        """Mengubah data pasien (setter otomatis memvalidasi)."""
        if nama is not None:
            self.nama = nama
        if umur is not None:
            self.umur = umur
        if jenis_kelamin is not None:
            self.jenis_kelamin = jenis_kelamin

    def tampilkan_kategori(self):
        """Akan di-override oleh class turunan (polymorphism)."""
        return "Pasien Umum"

    def tampilkan_data(self):
        jk = "Laki-laki" if self.jenis_kelamin == "L" else "Perempuan"
        return (f"[{self.no_rm}] {self.nama} | {self.umur} th | {jk} | "
                f"{self.tampilkan_kategori()}")

    def to_dict(self):
        return {"no_rm": self.no_rm, "nama": self.nama,
                "umur": self.umur, "jenis_kelamin": self.jenis_kelamin}


class PasienAnak(Pasien):
    """Pasien berumur di bawah 18 tahun (Inheritance dari Pasien)."""
    URUTAN = 1

    @classmethod
    def berlaku_untuk(cls, umur):
        return umur < 18

    def tampilkan_kategori(self):          # Polymorphism
        return "Pasien Anak (perlu pendamping wali)"


class PasienDewasa(Pasien):
    """Pasien berumur 18 tahun ke atas (Inheritance dari Pasien)."""
    URUTAN = 1

    @classmethod
    def berlaku_untuk(cls, umur):
        return umur >= 18

    def tampilkan_kategori(self):          # Polymorphism
        return "Pasien Dewasa"


# Daftar kategori pasien. Kategori baru (mis. PasienLansia) cukup dibuat sebagai
# subclass lalu didaftarkan di sini; fungsi buat_pasien() TIDAK perlu diubah (OCP).
KELAS_PASIEN = []


def daftarkan_kategori(kelas):
    """Mendaftarkan subclass Pasien sebagai kategori yang dikenali buat_pasien()."""
    if not issubclass(kelas, Pasien):
        raise ValueError("Kategori harus turunan dari Pasien.")
    if kelas not in KELAS_PASIEN:
        KELAS_PASIEN.append(kelas)
    return kelas


daftarkan_kategori(PasienAnak)
daftarkan_kategori(PasienDewasa)


def buat_pasien(no_rm, nama, umur, jenis_kelamin):
    """Pabrik objek: memilih class turunan yang paling spesifik untuk umur."""
    try:
        angka = int(umur)
    except (TypeError, ValueError):
        raise ValueError("Umur harus berupa angka.")
    cocok = [k for k in KELAS_PASIEN if k.berlaku_untuk(angka)]
    kelas = max(cocok, key=lambda k: k.URUTAN) if cocok else Pasien
    return kelas(no_rm, nama, umur, jenis_kelamin)


class ManajerPasien:
    """Mengelola kumpulan objek Pasien (disimpan dalam list)."""

    def __init__(self):
        self.daftar_pasien = []

    def _nomor_rm_berikutnya(self):
        angka = [int(p.no_rm.split("-")[1]) for p in self.daftar_pasien]
        return f"RM-{(max(angka) if angka else 0) + 1:04d}"

    def _cek_duplikat(self, pasien, kecuali_no_rm=None):
        """Menolak pasien dengan nama + umur + jenis kelamin yang sama dengan pasien lain."""
        for p in self.daftar_pasien:
            if p.no_rm == kecuali_no_rm:
                continue
            if (p.nama.lower() == pasien.nama.lower()
                    and p.umur == pasien.umur
                    and p.jenis_kelamin == pasien.jenis_kelamin):
                raise ValueError(f"Pasien sudah terdaftar dengan nomor {p.no_rm}.")

    def registrasi(self, nama, umur, jenis_kelamin):
        """Mendaftarkan pasien baru + mencegah data ganda."""
        pasien = buat_pasien(self._nomor_rm_berikutnya(), nama, umur, jenis_kelamin)
        self._cek_duplikat(pasien)
        pasien.validasi_data()
        self.daftar_pasien.append(pasien)
        return pasien

    def get(self, no_rm):
        for p in self.daftar_pasien:
            if p.no_rm == no_rm:
                return p
        return None

    def cari(self, kata_kunci=""):
        """Cari berdasarkan nomor RM atau nama. Kosong = tampilkan semua."""
        kata = str(kata_kunci).strip().lower()
        if not kata:
            return list(self.daftar_pasien)
        return [p for p in self.daftar_pasien
                if kata in p.no_rm.lower() or kata in p.nama.lower()]

    def ubah(self, no_rm, nama=None, umur=None, jenis_kelamin=None):
        """Ubah data pasien. Objek dibuat ulang agar kategori ikut menyesuaikan umur."""
        lama = self.get(no_rm)
        if lama is None:
            raise ValueError("Pasien tidak ditemukan.")
        baru = buat_pasien(
            no_rm,
            lama.nama if nama is None else nama,
            lama.umur if umur is None else umur,
            lama.jenis_kelamin if jenis_kelamin is None else jenis_kelamin,
        )
        self._cek_duplikat(baru, kecuali_no_rm=no_rm)        # [B-04]
        self.daftar_pasien[self.daftar_pasien.index(lama)] = baru
        return baru


# =====================================================================
# MODUL ANGGOTA 3 - PEMERIKSAAN, TINDAKAN, DAN BIAYA
# Tanggung jawab:
#   - Class Tindakan (nama, keterangan, biaya)
#   - Class LayananPemeriksaan: katalog tindakan, mencatat tindakan ke
#     kunjungan, menghitung total biaya, menyelesaikan kunjungan
#
# Konsep OOP di modul ini:
#   - Class & Object : Tindakan "Pemasangan Infus" = 1 objek
#   - Encapsulation  : biaya bersifat private, divalidasi di setter
#   - Interaksi objek: LayananPemeriksaan memakai objek Kunjungan (Anggota 2)
#
# Catatan: biaya hanya simulasi, TIDAK ada pembayaran online.
# =====================================================================


class Tindakan:
    """Satu tindakan medis beserta biayanya."""

    def __init__(self, nama_tindakan, biaya, keterangan=""):
        self.nama_tindakan = str(nama_tindakan).strip()
        self.keterangan = str(keterangan).strip()
        self.__biaya = 0
        self.biaya = biaya                 # lewat setter -> tervalidasi
        if not self.nama_tindakan:
            raise ValueError("Nama tindakan tidak boleh kosong.")

    @property
    def biaya(self):
        return self.__biaya

    @biaya.setter
    def biaya(self, nilai):
        try:
            nilai = int(nilai)
        except (TypeError, ValueError):
            raise ValueError("Biaya harus berupa angka.")
        if nilai < 0:
            raise ValueError("Biaya tidak boleh negatif.")
        self.__biaya = nilai

    def tampilkan_tindakan(self):
        return f"{self.nama_tindakan} - Rp{self.biaya:,}".replace(",", ".")

    def to_dict(self):
        return {"nama_tindakan": self.nama_tindakan,
                "biaya": self.biaya, "keterangan": self.keterangan}

    @classmethod
    def from_dict(cls, data):
        return cls(data["nama_tindakan"], data["biaya"], data.get("keterangan", ""))


# Daftar tindakan standar IGD (data simulasi)
KATALOG_AWAL = [
    ("Pemeriksaan Dokter", 50000, "Pemeriksaan awal oleh dokter jaga"),
    ("Cek Tanda Vital", 25000, "Tensi, nadi, suhu, pernapasan"),
    ("Pemasangan Infus", 75000, "Pemberian cairan infus"),
    ("Pemberian Obat", 40000, "Obat sesuai kebutuhan"),
    ("Jahit Luka", 150000, "Penjahitan luka ringan"),
    ("Cek Laboratorium", 120000, "Pemeriksaan darah sederhana"),
    ("Rontgen", 200000, "Foto rontgen"),
]


class LayananPemeriksaan:
    """Mengelola pencatatan tindakan & perhitungan biaya pada sebuah Kunjungan."""

    def __init__(self):
        self.katalog = [Tindakan(n, b, k) for n, b, k in KATALOG_AWAL]

    def ambil_dari_katalog(self, indeks):
        """Mengambil salinan Tindakan dari katalog berdasarkan nomor urut."""
        try:
            indeks = int(indeks)
        except (ValueError, TypeError):
            raise ValueError("Tindakan tidak ada di katalog.")
        # [B-05] indeks negatif (-1) dulu lolos karena Python membaca list dari belakang
        if not 0 <= indeks < len(self.katalog):
            raise ValueError("Tindakan tidak ada di katalog.")
        asli = self.katalog[indeks]
        return Tindakan(asli.nama_tindakan, asli.biaya, asli.keterangan)

    def catat_tindakan(self, kunjungan, tindakan):
        """Menambahkan tindakan ke kunjungan yang sedang diperiksa."""
        if kunjungan.status != "DIPERIKSA":
            raise ValueError("Tindakan hanya bisa dicatat saat pasien sedang diperiksa.")
        kunjungan.tambah_tindakan(tindakan)
        return tindakan

    def hitung_total_biaya(self, kunjungan):
        """Menjumlahkan biaya semua tindakan pada kunjungan."""
        return sum(t.biaya for t in kunjungan.tindakan)

    def selesaikan_kunjungan(self, kunjungan, diagnosis):
        """Menyelesaikan kunjungan dan mengembalikan total biaya."""
        if not kunjungan.tindakan:
            raise ValueError("Catat minimal 1 tindakan sebelum menyelesaikan kunjungan.")
        total = self.hitung_total_biaya(kunjungan)
        kunjungan.selesaikan(diagnosis, total)
        return total


# =====================================================================
# MODUL ANGGOTA 2 - KUNJUNGAN DAN ANTREAN IGD
# Tanggung jawab:
#   - Class Kunjungan: keluhan, prioritas, status, tindakan yang diterima
#   - Class Antrean : nomor antrean, urutan berdasarkan prioritas,
#                     memanggil pasien berikutnya
#
# Konsep OOP di modul ini:
#   - Relasi antarobjek : Kunjungan MEMILIKI 1 Pasien (Anggota 1)
#                         Kunjungan MEMILIKI banyak Tindakan (Anggota 3)
#                         Antrean MENGELOLA banyak Kunjungan
#   - Encapsulation     : status bersifat private; hanya berubah lewat
#                         method panggil() dan selesaikan()
#
# Catatan: prioritas hanya SIMULASI pembelajaran, bukan penilaian medis asli.
# =====================================================================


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


# =====================================================================
# MODUL ANGGOTA 4 - SISTEM (RumahSakit), PENYIMPANAN, INTEGRASI
# Tanggung jawab:
#   - Penyimpanan (abstraksi) + PenyimpananJSON + PenyimpananMemori
#   - Class RumahSakit : pengendali utama, menggabungkan semua modul
#   - Tampilan Flask sekarang ada di anggota4_tampilan.py (SRP)
#
# Konsep OOP di modul ini:
#   - Komposisi / interaksi objek: RumahSakit MEMILIKI ManajerPasien,
#     Antrean, LayananPemeriksaan, dan sebuah Penyimpanan
#   - Encapsulation: class lain tidak menyentuh file JSON secara langsung
#   - DIP: RumahSakit bergantung pada abstraksi Penyimpanan, bukan pada JSON
#
# PERUBAHAN PERBAIKAN BUG & SOLID (lihat catatan_bug/CATATAN_BUG.md):
#   - B-02 : RumahSakit.ubah_pasien() menyegarkan objek pasien di Kunjungan
#   - B-06 : penulisan JSON atomik + pesan jelas bila file rusak
#   - B-07 : kunjungan yatim (pasien tidak ada) tidak lagi dibuang diam-diam
#
# Cara menjalankan:  python anggota4_sistem.py   -> buka http://127.0.0.1:5000
# =====================================================================


class DataRusakError(ValueError):
    """Dilempar bila data tersimpan tidak bisa dibaca / tidak konsisten."""


class Penyimpanan(ABC):
    """Kontrak penyimpanan: RumahSakit hanya perlu tahu dua operasi ini (ISP: kecil & fokus)."""

    @abstractmethod
    def simpan(self, data):
        ...

    @abstractmethod
    def muat(self):
        ...


class PenyimpananJSON(Penyimpanan):
    """Membaca dan menulis data sistem ke file JSON."""

    def __init__(self, nama_file="data_igd.json"):
        self.nama_file = nama_file

    def simpan(self, data):
        # [B-06] tulis ke file sementara lalu ganti: bila program mati di tengah
        # penulisan, file lama tidak ikut rusak.
        sementara = self.nama_file + ".tmp"
        with open(sementara, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(sementara, self.nama_file)

    def muat(self):
        if not os.path.exists(self.nama_file):
            return {"pasien": [], "kunjungan": []}
        try:
            with open(self.nama_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise DataRusakError(
                f"File {self.nama_file} rusak (bukan JSON yang valid): {e}") from e
        if not isinstance(data, dict):
            raise DataRusakError(f"Isi {self.nama_file} harus berupa objek JSON.")
        data.setdefault("pasien", [])                      # kunci hilang -> anggap kosong
        data.setdefault("kunjungan", [])
        return data


class PenyimpananMemori(Penyimpanan):
    """Penyimpanan di memori saja (tanpa file). Berguna untuk uji dan bukti DIP:
    RumahSakit tetap jalan walau 'detail' penyimpanannya diganti."""

    def __init__(self):
        self.data = {"pasien": [], "kunjungan": []}

    def simpan(self, data):
        self.data = json.loads(json.dumps(data))           # salinan, seperti membaca ulang

    def muat(self):
        return json.loads(json.dumps(self.data))


class RumahSakit:
    """Pengendali utama sistem IGD: menghubungkan semua objek.

    Semua parameter selain nama_file bersifat opsional, sehingga pemakaian lama
    RumahSakit("data.json") tetap berjalan. Isi parameter untuk mengganti komponen (DIP).
    """

    def __init__(self, nama_file="data_igd.json", penyimpanan=None,
                 pasien=None, antrean=None, layanan=None):
        self.pasien = pasien if pasien is not None else ManajerPasien()
        self.antrean = antrean if antrean is not None else Antrean()
        self.layanan = layanan if layanan is not None else LayananPemeriksaan()
        self.penyimpanan = penyimpanan if penyimpanan is not None else PenyimpananJSON(nama_file)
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

    def ubah_pasien(self, no_rm, nama=None, umur=None, jenis_kelamin=None):
        """[B-02] ManajerPasien.ubah() membuat objek Pasien baru; kunjungan yang
        masih memegang objek lama harus diarahkan ke objek baru."""
        baru = self.pasien.ubah(no_rm, nama, umur, jenis_kelamin)
        for k in self.daftar_kunjungan:
            if k.pasien.no_rm == no_rm:
                k.pasien = baru
        self.simpan()
        return baru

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
        try:
            self.pasien.daftar_pasien = [buat_pasien(**d) for d in data["pasien"]]
        except (TypeError, KeyError) as e:
            raise DataRusakError(f"Data pasien tidak lengkap: {e}") from e
        self.antrean.daftar_kunjungan = []
        for d in data["kunjungan"]:
            pasien = self.pasien.get(d.get("no_rm"))
            if pasien is None:
                # [B-07] dulu dilewati diam-diam, lalu hilang permanen pada simpan() berikutnya
                raise DataRusakError(
                    f"Kunjungan {d.get('id')} merujuk pasien {d.get('no_rm')} yang tidak ada.")
            try:
                self.antrean.tambah(Kunjungan.from_dict(d, pasien))
            except KeyError as e:
                raise DataRusakError(
                    f"Data kunjungan {d.get('id')} kehilangan kolom {e}.") from e


# =====================================================================
# MODUL ANGGOTA 4 (bagian 2) - TAMPILAN FLASK
# Dipisah dari anggota4_sistem.py pada tahap perbaikan (prinsip SRP):
#   - anggota4_sistem.py   : logika sistem (RumahSakit) + penyimpanan data
#   - anggota4_tampilan.py : template HTML + route Flask
#
# Cara menjalankan:  python anggota4_sistem.py   -> buka http://127.0.0.1:5000
#                    (atau langsung: python anggota4_tampilan.py)
# =====================================================================


# =====================================================================
#  TAMPILAN FLASK
# =====================================================================
TEMPLATES = {
    "base.html": """<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ judul }} - SI IGD</title>
<style>
 body{font-family:system-ui,sans-serif;margin:0;background:#f4f6f8;color:#222}
 nav{background:#b71c1c;padding:12px 20px}
 nav a{color:#fff;margin-right:18px;text-decoration:none;font-weight:600}
 main{max-width:960px;margin:24px auto;padding:0 16px}
 .card{background:#fff;border-radius:8px;padding:18px;margin-bottom:18px;box-shadow:0 1px 3px #0002}
 .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}
 .stat{font-size:2rem;font-weight:700;color:#b71c1c}
 table{width:100%;border-collapse:collapse}
 th,td{text-align:left;padding:8px;border-bottom:1px solid #ddd;font-size:.92rem}
 input,select,textarea{padding:8px;margin:4px 6px 4px 0;border:1px solid #bbb;border-radius:5px}
 button,.btn{background:#b71c1c;color:#fff;border:0;padding:8px 14px;border-radius:5px;cursor:pointer;text-decoration:none;font-size:.9rem}
 .ok{background:#e8f5e9;border-left:4px solid #2e7d32;padding:10px;margin-bottom:12px}
 .err{background:#ffebee;border-left:4px solid #c62828;padding:10px;margin-bottom:12px}
 .p1{color:#c62828;font-weight:700}.p2{color:#f9a825;font-weight:700}.p3{color:#2e7d32;font-weight:700}
</style></head><body>
<nav><a href="{{ url_for('dashboard') }}">Dashboard</a>
<a href="{{ url_for('data_pasien') }}">Data Pasien</a>
<a href="{{ url_for('pendaftaran_igd') }}">Pendaftaran IGD</a>
<a href="{{ url_for('antrean_igd') }}">Antrean IGD</a>
<a href="{{ url_for('pemeriksaan') }}">Pemeriksaan</a>
<a href="{{ url_for('riwayat') }}">Riwayat</a></nav>
<main>
{% with pesan = get_flashed_messages(with_categories=true) %}
 {% for kategori, isi in pesan %}<div class="{{ 'ok' if kategori == 'ok' else 'err' }}">{{ isi }}</div>{% endfor %}
{% endwith %}
<h2>{{ judul }}</h2>
{% block isi %}{% endblock %}
</main></body></html>""",

    "dashboard.html": """{% extends 'base.html' %}{% block isi %}
<div class="grid">
 <div class="card">Total Pasien<div class="stat">{{ l.total_pasien }}</div></div>
 <div class="card">Menunggu<div class="stat">{{ l.menunggu }}</div></div>
 <div class="card">Sedang Diperiksa<div class="stat">{{ l.diperiksa }}</div></div>
 <div class="card">Selesai<div class="stat">{{ l.selesai }}</div></div>
 <div class="card">Total Biaya<div class="stat" style="font-size:1.3rem">{{ rp(l.total_biaya) }}</div></div>
</div>
<div class="card"><b>Alur demo:</b> Data Pasien &rarr; Pendaftaran IGD &rarr; Antrean (panggil) &rarr; Pemeriksaan (tindakan) &rarr; Selesai &rarr; Riwayat.</div>
{% endblock %}""",

    "pasien.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><b>Registrasi Pasien Baru</b>
<form method="post" action="{{ url_for('tambah_pasien') }}">
 <input name="nama" placeholder="Nama pasien" required>
 <input name="umur" type="number" min="0" max="120" placeholder="Umur" required>
 <select name="jenis_kelamin"><option value="L">Laki-laki</option><option value="P">Perempuan</option></select>
 <button>Daftarkan</button></form></div>
<div class="card"><form method="get">
 <input name="q" value="{{ q }}" placeholder="Cari nama / nomor RM"><button>Cari</button></form><br>
<table><tr><th>No. RM</th><th>Nama</th><th>Umur</th><th>JK</th><th>Kategori</th><th></th></tr>
{% for p in daftar %}<tr><td>{{ p.no_rm }}</td><td>{{ p.nama }}</td><td>{{ p.umur }}</td>
<td>{{ p.jenis_kelamin }}</td><td>{{ p.tampilkan_kategori() }}</td>
<td><a href="{{ url_for('ubah_pasien', no_rm=p.no_rm) }}">Ubah</a></td></tr>
{% else %}<tr><td colspan="6">Belum ada data.</td></tr>{% endfor %}</table></div>
{% endblock %}""",

    "ubah_pasien.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><form method="post">
 <input name="nama" value="{{ p.nama }}" required>
 <input name="umur" type="number" value="{{ p.umur }}" required>
 <select name="jenis_kelamin">
  <option value="L" {{ 'selected' if p.jenis_kelamin == 'L' }}>Laki-laki</option>
  <option value="P" {{ 'selected' if p.jenis_kelamin == 'P' }}>Perempuan</option></select>
 <button>Simpan Perubahan</button></form></div>{% endblock %}""",

    "pendaftaran.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><form method="post">
 <select name="no_rm" required><option value="">-- pilih pasien --</option>
 {% for p in pasien %}<option value="{{ p.no_rm }}">{{ p.no_rm }} - {{ p.nama }}</option>{% endfor %}</select><br>
 <textarea name="keluhan" rows="3" cols="50" placeholder="Keluhan pasien" required></textarea><br>
 <select name="prioritas">{% for k, v in prioritas.items() %}<option value="{{ k }}">{{ v }}</option>{% endfor %}</select>
 <button>Daftarkan ke IGD</button></form>
 <small>Penentuan prioritas hanya simulasi pembelajaran, bukan penilaian medis.</small></div>{% endblock %}""",

    "antrean.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><b>Antrean Menunggu</b>
<form method="post" action="{{ url_for('panggil') }}" style="float:right"><button>Panggil Berikutnya</button></form>
<table><tr><th>No.</th><th>ID</th><th>Pasien</th><th>Keluhan</th><th>Prioritas</th></tr>
{% for k in antrean %}<tr><td>{{ k.nomor_antrean }}</td><td>{{ k.id }}</td><td>{{ k.pasien.nama }}</td>
<td>{{ k.keluhan }}</td><td class="p{{ k.prioritas }}">{{ k.label_prioritas }}</td></tr>
{% else %}<tr><td colspan="5">Antrean kosong.</td></tr>{% endfor %}</table></div>{% endblock %}""",

    "pemeriksaan.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><b>Pasien Sedang Diperiksa</b><table>
<tr><th>ID</th><th>Pasien</th><th>Keluhan</th><th></th></tr>
{% for k in diperiksa %}<tr><td>{{ k.id }}</td><td>{{ k.pasien.nama }}</td><td>{{ k.keluhan }}</td>
<td><a class="btn" href="{{ url_for('detail_pemeriksaan', id_k=k.id) }}">Periksa</a></td></tr>
{% else %}<tr><td colspan="4">Tidak ada pasien yang sedang diperiksa.</td></tr>{% endfor %}</table></div>{% endblock %}""",

    "detail_pemeriksaan.html": """{% extends 'base.html' %}{% block isi %}
<div class="card">{{ k.pasien.tampilkan_data() }}<br>Keluhan: {{ k.keluhan }}
 (<span class="p{{ k.prioritas }}">{{ k.label_prioritas }}</span>)</div>
<div class="card"><b>Catat Tindakan</b>
<form method="post" action="{{ url_for('tambah_tindakan', id_k=k.id) }}">
 <select name="indeks">{% for t in katalog %}<option value="{{ loop.index0 }}">{{ t.tampilkan_tindakan() }}</option>{% endfor %}</select>
 <button>Tambah</button></form><br>
<table><tr><th>Tindakan</th><th>Biaya</th></tr>
{% for t in k.tindakan %}<tr><td>{{ t.nama_tindakan }}</td><td>{{ rp(t.biaya) }}</td></tr>
{% else %}<tr><td colspan="2">Belum ada tindakan.</td></tr>{% endfor %}
<tr><th>Total</th><th>{{ rp(total) }}</th></tr></table></div>
<div class="card"><form method="post" action="{{ url_for('selesai', id_k=k.id) }}">
 <input name="diagnosis" placeholder="Diagnosis sederhana" required size="40">
 <button>Selesaikan Kunjungan</button></form></div>{% endblock %}""",

    "riwayat.html": """{% extends 'base.html' %}{% block isi %}
<div class="card"><table>
<tr><th>ID</th><th>Pasien</th><th>Keluhan</th><th>Diagnosis</th><th>Tindakan</th><th>Total Biaya</th></tr>
{% for k in riwayat %}<tr><td>{{ k.id }}</td><td>{{ k.pasien.nama }}</td><td>{{ k.keluhan }}</td>
<td>{{ k.diagnosis }}</td><td>{% for t in k.tindakan %}{{ t.nama_tindakan }}{{ ', ' if not loop.last }}{% endfor %}</td>
<td>{{ rp(k.total_biaya) }}</td></tr>
{% else %}<tr><td colspan="6">Belum ada kunjungan selesai.</td></tr>{% endfor %}</table></div>{% endblock %}""",
}


def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


def buat_app(nama_file="data_igd.json", rs=None):
    """rs boleh diisi objek RumahSakit dari luar (mis. untuk uji) -> DIP."""
    app = Flask(__name__)
    app.secret_key = os.environ.get("IGD_SECRET_KEY", "igd-oop-demo")   # demo; ganti saat dipakai nyata
    app.jinja_loader = DictLoader(TEMPLATES)
    app.jinja_env.globals["rp"] = rupiah
    rs = rs if rs is not None else RumahSakit(nama_file)

    def tampil(nama, judul, **konteks):
        return render_template(nama, judul=judul, **konteks)

    def coba(aksi, pesan_sukses, tujuan, **tujuan_args):
        """Menjalankan aksi; menangkap ValueError sebagai pesan kesalahan."""
        try:
            hasil = aksi()
            flash(pesan_sukses(hasil) if callable(pesan_sukses) else pesan_sukses, "ok")
        except ValueError as e:
            flash(str(e), "err")
        return redirect(url_for(tujuan, **tujuan_args))

    @app.route("/")
    def dashboard():
        return tampil("dashboard.html", "Dashboard IGD", l=rs.laporan())

    @app.route("/pasien")
    def data_pasien():
        q = request.args.get("q", "")
        return tampil("pasien.html", "Data Pasien", daftar=rs.cari_pasien(q), q=q)

    @app.route("/pasien/tambah", methods=["POST"])
    def tambah_pasien():
        f = request.form
        return coba(lambda: rs.registrasi(f["nama"], f["umur"], f["jenis_kelamin"]),
                    lambda p: f"Pasien terdaftar dengan nomor {p.no_rm}.", "data_pasien")

    @app.route("/pasien/<no_rm>/ubah", methods=["GET", "POST"])
    def ubah_pasien(no_rm):
        p = rs.pasien.get(no_rm)
        if p is None:
            flash("Pasien tidak ditemukan.", "err")
            return redirect(url_for("data_pasien"))
        if request.method == "POST":
            f = request.form
            # [B-02] lewat RumahSakit.ubah_pasien agar Kunjungan ikut memakai objek pasien terbaru
            return coba(lambda: rs.ubah_pasien(no_rm, f["nama"], f["umur"], f["jenis_kelamin"]),
                        "Data pasien diperbarui.", "data_pasien")
        return tampil("ubah_pasien.html", f"Ubah Data {no_rm}", p=p)

    @app.route("/igd/daftar", methods=["GET", "POST"])
    def pendaftaran_igd():
        if request.method == "POST":
            f = request.form
            return coba(lambda: rs.daftar_igd(f["no_rm"], f["keluhan"], f["prioritas"]),
                        lambda k: f"Kunjungan {k.id} masuk antrean #{k.nomor_antrean}.",
                        "antrean_igd")
        return tampil("pendaftaran.html", "Pendaftaran IGD",
                      pasien=rs.daftar_pasien, prioritas=PRIORITAS)

    @app.route("/antrean")
    def antrean_igd():
        return tampil("antrean.html", "Antrean IGD", antrean=rs.antrean.tampilkan_antrean())

    @app.route("/antrean/panggil", methods=["POST"])
    def panggil():
        return coba(rs.panggil_berikutnya,
                    lambda k: f"Memanggil {k.pasien.nama} ({k.id}).", "pemeriksaan")

    @app.route("/pemeriksaan")
    def pemeriksaan():
        return tampil("pemeriksaan.html", "Pemeriksaan",
                      diperiksa=rs.antrean.sedang_diperiksa())

    @app.route("/pemeriksaan/<id_k>")
    def detail_pemeriksaan(id_k):
        k = rs.antrean.cari(id_k)
        if k is None:
            flash("Kunjungan tidak ditemukan.", "err")
            return redirect(url_for("pemeriksaan"))
        return tampil("detail_pemeriksaan.html", f"Pemeriksaan {k.id}", k=k,
                      katalog=rs.layanan.katalog, total=rs.layanan.hitung_total_biaya(k))

    @app.route("/pemeriksaan/<id_k>/tindakan", methods=["POST"])
    def tambah_tindakan(id_k):
        return coba(lambda: rs.catat_tindakan(id_k, request.form["indeks"]),
                    lambda t: f"Tindakan dicatat: {t.nama_tindakan}.",
                    "detail_pemeriksaan", id_k=id_k)

    @app.route("/pemeriksaan/<id_k>/selesai", methods=["POST"])
    def selesai(id_k):
        # [B-01] dulu: rs.antrean.cari(id_k).status -> AttributeError (HTTP 500) bila ID tidak ada
        try:
            total = rs.selesaikan(id_k, request.form["diagnosis"])
        except ValueError as e:
            flash(str(e), "err")
            ada = rs.antrean.cari(id_k) is not None
            return redirect(url_for("detail_pemeriksaan", id_k=id_k) if ada
                            else url_for("pemeriksaan"))
        flash(f"Kunjungan selesai. Total biaya {rupiah(total)}.", "ok")
        return redirect(url_for("riwayat"))

    @app.route("/riwayat")
    def riwayat():
        return tampil("riwayat.html", "Riwayat Kunjungan", riwayat=rs.antrean.riwayat())

    app.rs = rs
    return app


if __name__ == "__main__":
    buat_app().run(debug=True)
