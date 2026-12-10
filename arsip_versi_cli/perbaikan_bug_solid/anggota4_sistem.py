"""
=====================================================================
MODUL ANGGOTA 4 - SISTEM (RumahSakit), PENYIMPANAN, INTEGRASI
=====================================================================
Tanggung jawab:
  - Penyimpanan (abstraksi) + PenyimpananJSON + PenyimpananMemori
  - Class RumahSakit : pengendali utama, menggabungkan semua modul
  - Tampilan Flask sekarang ada di anggota4_tampilan.py (SRP)

Konsep OOP di modul ini:
  - Komposisi / interaksi objek: RumahSakit MEMILIKI ManajerPasien,
    Antrean, LayananPemeriksaan, dan sebuah Penyimpanan
  - Encapsulation: class lain tidak menyentuh file JSON secara langsung
  - DIP: RumahSakit bergantung pada abstraksi Penyimpanan, bukan pada JSON

PERUBAHAN PERBAIKAN BUG & SOLID (lihat catatan_bug/CATATAN_BUG.md):
  - B-02 : RumahSakit.ubah_pasien() menyegarkan objek pasien di Kunjungan
  - B-06 : penulisan JSON atomik + pesan jelas bila file rusak
  - B-07 : kunjungan yatim (pasien tidak ada) tidak lagi dibuang diam-diam

Cara menjalankan:  python anggota4_sistem.py   -> buka http://127.0.0.1:5000
"""
import json
import os
from abc import ABC, abstractmethod

from anggota1_pasien import ManajerPasien, buat_pasien
from anggota2_kunjungan_antrean import Antrean, Kunjungan
from anggota3_tindakan_biaya import LayananPemeriksaan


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


# --- shim:mulai (dibuang otomatis saat membuat igd_full.py) ---
def __getattr__(nama):
    """Agar `from anggota4_sistem import buat_app` (tes lama) tetap bekerja
    walau tampilan Flask sudah dipindah ke anggota4_tampilan.py."""
    if nama == "buat_app":
        from anggota4_tampilan import buat_app
        return buat_app
    raise AttributeError(nama)


# --- shim:selesai ---
if __name__ == "__main__":
    from anggota4_tampilan import buat_app
    buat_app().run(debug=True)
