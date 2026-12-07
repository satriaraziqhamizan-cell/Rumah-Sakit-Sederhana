"""
REPOSITORY - semua urusan menyimpan/membaca data ada di sini.

SOLID di file ini:
  I : dua kontrak kecil. PembacaKunjungan (baca) dan PenulisKunjungan (tulis).
      Class yang hanya perlu membaca tidak dipaksa tahu cara menulis.
  D : AntreanService (services.py) bergantung pada kontrak ABC di bawah,
      bukan pada SQLite. Implementasi bisa ditukar (SQLite <-> Memori).
  S : tugas file ini cuma satu: penyimpanan. Aturan antrean ada di services.py.
"""
from abc import ABC, abstractmethod

from .kunjungan import Kunjungan
from .pasien import buat_pasien


# ---------------- Kontrak (abstraksi) ----------------
class PembacaKunjungan(ABC):
    @abstractmethod
    def semua(self):
        """Mengembalikan list Kunjungan, urut dari yang paling awal."""

    @abstractmethod
    def ambil(self, id_kunjungan):
        """Mengembalikan Kunjungan, atau None bila tidak ada."""


class PenulisKunjungan(ABC):
    @abstractmethod
    def tambah(self, kunjungan):
        """Menyimpan kunjungan baru (beserta pasiennya) dan mengisi id-nya."""

    @abstractmethod
    def perbarui(self, kunjungan):
        """Menyimpan perubahan kunjungan (beserta pasiennya)."""


# ---------------- Implementasi 1: SQLite ----------------
class SqliteKunjunganRepository(PembacaKunjungan, PenulisKunjungan):
    _SELECT = """
        SELECT k.id, k.keluhan, k.prioritas, k.nomor_antrean, k.status,
               k.diagnosis, k.waktu_daftar,
               p.id AS pasien_id, p.nama, p.umur, p.jenis_kelamin
        FROM kunjungan k JOIN pasien p ON p.id = k.pasien_id
    """

    def __init__(self, db):
        self.db = db

    @staticmethod
    def _ke_objek(r):
        pasien = buat_pasien(r["nama"], r["umur"], r["jenis_kelamin"], id=r["pasien_id"])
        return Kunjungan(pasien, r["keluhan"], r["prioritas"], id=r["id"],
                         nomor_antrean=r["nomor_antrean"], status=r["status"],
                         diagnosis=r["diagnosis"], waktu_daftar=r["waktu_daftar"])

    def semua(self):
        rows = self.db.execute(self._SELECT + " ORDER BY k.id").fetchall()
        return [self._ke_objek(r) for r in rows]

    def ambil(self, id_kunjungan):
        r = self.db.execute(self._SELECT + " WHERE k.id = ?", (id_kunjungan,)).fetchone()
        return self._ke_objek(r) if r else None

    def tambah(self, kunjungan):
        p = kunjungan.pasien
        if p.id is None:
            cur = self.db.execute(
                "INSERT INTO pasien (nama, umur, jenis_kelamin) VALUES (?, ?, ?)",
                (p.nama, p.umur, p.jenis_kelamin))
            p.id = cur.lastrowid
        cur = self.db.execute(
            "INSERT INTO kunjungan (pasien_id, keluhan, prioritas, nomor_antrean,"
            " status, diagnosis, waktu_daftar) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (p.id, kunjungan.keluhan, kunjungan.prioritas, kunjungan.nomor_antrean,
             kunjungan.status, kunjungan.diagnosis, kunjungan.waktu_daftar))
        kunjungan.id = cur.lastrowid
        self.db.commit()

    def perbarui(self, kunjungan):
        p = kunjungan.pasien
        self.db.execute(
            "UPDATE pasien SET nama = ?, umur = ?, jenis_kelamin = ? WHERE id = ?",
            (p.nama, p.umur, p.jenis_kelamin, p.id))
        self.db.execute(
            "UPDATE kunjungan SET keluhan = ?, prioritas = ?, status = ?, diagnosis = ?"
            " WHERE id = ?",
            (kunjungan.keluhan, kunjungan.prioritas, kunjungan.status,
             kunjungan.diagnosis, kunjungan.id))
        self.db.commit()


# ---------------- Implementasi 2: Memori (bukti DIP, dipakai di tes) ----------------
class MemoriKunjunganRepository(PembacaKunjungan, PenulisKunjungan):
    """Tanpa database. AntreanService tetap jalan tanpa diubah sama sekali."""

    def __init__(self):
        self._data = {}
        self._id_kunjungan = 0
        self._id_pasien = 0

    def semua(self):
        return [self._data[i] for i in sorted(self._data)]

    def ambil(self, id_kunjungan):
        return self._data.get(id_kunjungan)

    def tambah(self, kunjungan):
        if kunjungan.pasien.id is None:
            self._id_pasien += 1
            kunjungan.pasien.id = self._id_pasien
        self._id_kunjungan += 1
        kunjungan.id = self._id_kunjungan
        self._data[kunjungan.id] = kunjungan

    def perbarui(self, kunjungan):
        self._data[kunjungan.id] = kunjungan
