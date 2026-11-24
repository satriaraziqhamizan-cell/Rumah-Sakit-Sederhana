"""
=====================================================================
MODUL ANGGOTA 1 - DATA PASIEN
=====================================================================
Tanggung jawab:
  - Class Pasien (+ turunan PasienAnak, PasienDewasa)
  - Class ManajerPasien: registrasi, cari, ubah, cegah data ganda

Konsep OOP di modul ini:
  - Class & Object   : Pasien dibuat menjadi objek (mis. pasien "Andi")
  - Encapsulation    : atribut private (__no_rm, __nama, __umur, ...)
                       diakses lewat property + validasi di setter
  - Inheritance      : PasienAnak & PasienDewasa mewarisi Pasien
  - Polymorphism     : tampilkan_kategori() beda isi di tiap turunan

Kesepakatan tim: identitas pasien SELALU memakai nama atribut `no_rm`.
"""


class Pasien:
    """Class dasar yang menyimpan identitas pasien."""

    JENIS_VALID = ("L", "P")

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

    def tampilkan_kategori(self):          # Polymorphism
        return "Pasien Anak (perlu pendamping wali)"


class PasienDewasa(Pasien):
    """Pasien berumur 18 tahun ke atas (Inheritance dari Pasien)."""

    def tampilkan_kategori(self):          # Polymorphism
        return "Pasien Dewasa"


def buat_pasien(no_rm, nama, umur, jenis_kelamin):
    """Pabrik objek: memilih class turunan sesuai umur."""
    try:
        anak = int(umur) < 18
    except (TypeError, ValueError):
        raise ValueError("Umur harus berupa angka.")
    kelas = PasienAnak if anak else PasienDewasa
    return kelas(no_rm, nama, umur, jenis_kelamin)


class ManajerPasien:
    """Mengelola kumpulan objek Pasien (disimpan dalam list)."""

    def __init__(self):
        self.daftar_pasien = []

    def _nomor_rm_berikutnya(self):
        angka = [int(p.no_rm.split("-")[1]) for p in self.daftar_pasien]
        return f"RM-{(max(angka) if angka else 0) + 1:04d}"

    def registrasi(self, nama, umur, jenis_kelamin):
        """Mendaftarkan pasien baru + mencegah data ganda."""
        pasien = buat_pasien(self._nomor_rm_berikutnya(), nama, umur, jenis_kelamin)
        for p in self.daftar_pasien:
            if (p.nama.lower() == pasien.nama.lower()
                    and p.umur == pasien.umur
                    and p.jenis_kelamin == pasien.jenis_kelamin):
                raise ValueError(f"Pasien sudah terdaftar dengan nomor {p.no_rm}.")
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
        self.daftar_pasien[self.daftar_pasien.index(lama)] = baru
        return baru
