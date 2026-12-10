class Pasien:
    JENIS_VALID = ("L", "P")
    URUTAN = 0

    @classmethod
    def berlaku_untuk(cls, umur):
        return True

    def __init__(self, nama, umur, jenis_kelamin, id=None):
        self.id = id
        self.__nama = ""
        self.__umur = 0
        self.__jenis_kelamin = "L"

        self.nama = nama
        self.umur = umur
        self.jenis_kelamin = jenis_kelamin

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        nilai = str(nilai).strip()
        if len(nilai) < 2:
            raise ValueError("Nama pasien minimal 2 karakter.")
        if len(nilai) > 100:
            raise ValueError("Nama pasien maksimal 100 karakter.")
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

    def tampilkan_kategori(self):
        return "Pasien Umum"

    def sama_dengan(self, lain):
        return (self.nama.lower() == lain.nama.lower()
                and self.umur == lain.umur
                and self.jenis_kelamin == lain.jenis_kelamin)


class PasienAnak(Pasien):
    URUTAN = 1

    @classmethod
    def berlaku_untuk(cls, umur):
        return umur < 18

    def tampilkan_kategori(self):
        return "Pasien Anak (perlu pendamping wali)"


class PasienDewasa(Pasien):
    URUTAN = 1

    @classmethod
    def berlaku_untuk(cls, umur):
        return umur >= 18

    def tampilkan_kategori(self):
        return "Pasien Dewasa"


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
    try:
        angka = int(umur)
    except (TypeError, ValueError):
        raise ValueError("Umur harus berupa angka.")
    cocok = [k for k in KATEGORI_PASIEN if k.berlaku_untuk(angka)]
    kelas = max(cocok, key=lambda k: k.URUTAN) if cocok else Pasien
    return kelas(nama, umur, jenis_kelamin, id=id)
