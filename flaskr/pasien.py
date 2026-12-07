"""
PASIEN - kelas OOP untuk data pasien (tidak tahu soal Flask atau database).

OOP:
  Class & Object : Pasien dibuat menjadi objek
  Encapsulation  : atribut private (__nama, __umur, __jenis_kelamin) lewat
                   property + validasi di setter
  Inheritance    : PasienAnak & PasienDewasa mewarisi Pasien
  Polymorphism   : tampilkan_kategori() isinya beda di tiap turunan

SOLID di file ini:
  S : Pasien hanya mengurus data & aturan pasien
  O : kategori baru cukup subclass + daftarkan_kategori()
  L : PasienAnak / PasienDewasa bisa dipakai di mana pun Pasien dipakai
"""


class Pasien:
    """Class dasar: identitas pasien."""

    JENIS_VALID = ("L", "P")
    URUTAN = 0  # makin besar = makin spesifik (dipakai buat_pasien)

    @classmethod
    def berlaku_untuk(cls, umur):
        """Apakah kategori ini cocok untuk umur tertentu? Class dasar cocok untuk semua."""
        return True

    def __init__(self, nama, umur, jenis_kelamin, id=None):
        self.id = id
        self.__nama = ""
        self.__umur = 0
        self.__jenis_kelamin = "L"
        # lewat setter supaya langsung tervalidasi
        self.nama = nama
        self.umur = umur
        self.jenis_kelamin = jenis_kelamin

    # ---------- Encapsulation: property (getter + setter) ----------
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
        # [LSP] subclass wajib menjaga janji kategorinya.
        # Tanpa baris ini PasienAnak bisa berumur 40 -> subclass merusak janji induknya.
        if not self.berlaku_untuk(nilai):
            raise ValueError(
                f"Umur {nilai} tidak sesuai kategori '{self.tampilkan_kategori()}'.")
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
    def tampilkan_kategori(self):
        """Di-override oleh turunan (Polymorphism)."""
        return "Pasien Umum"

    def sama_dengan(self, lain):
        """Dianggap pasien yang sama bila nama + umur + jenis kelamin sama."""
        return (self.nama.lower() == lain.nama.lower()
                and self.umur == lain.umur
                and self.jenis_kelamin == lain.jenis_kelamin)


class PasienAnak(Pasien):
    """Inheritance: pasien di bawah 18 tahun."""
    URUTAN = 1

    @classmethod
    def berlaku_untuk(cls, umur):
        return umur < 18

    def tampilkan_kategori(self):  # Polymorphism
        return "Pasien Anak (perlu pendamping wali)"


class PasienDewasa(Pasien):
    """Inheritance: pasien 18 tahun ke atas."""
    URUTAN = 1

    @classmethod
    def berlaku_untuk(cls, umur):
        return umur >= 18

    def tampilkan_kategori(self):  # Polymorphism
        return "Pasien Dewasa"


# ---------- [OCP] Terbuka untuk ditambah, tertutup untuk diubah ----------
# Kategori baru (mis. PasienLansia) cukup subclass + daftarkan_kategori().
# buat_pasien() TIDAK perlu diedit.
KATEGORI_PASIEN = []


def daftarkan_kategori(kelas):
    if not issubclass(kelas, Pasien):
        raise ValueError("Kategori harus turunan dari Pasien.")
    if kelas not in KATEGORI_PASIEN:
        KATEGORI_PASIEN.append(kelas)
    return kelas


daftarkan_kategori(PasienAnak)
daftarkan_kategori(PasienDewasa)


def buat_pasien(nama, umur, jenis_kelamin, id=None):
    """Pabrik objek: memilih class yang paling spesifik untuk umur tersebut."""
    try:
        angka = int(umur)
    except (TypeError, ValueError):
        raise ValueError("Umur harus berupa angka.")
    cocok = [k for k in KATEGORI_PASIEN if k.berlaku_untuk(angka)]
    kelas = max(cocok, key=lambda k: k.URUTAN) if cocok else Pasien
    return kelas(nama, umur, jenis_kelamin, id=id)
