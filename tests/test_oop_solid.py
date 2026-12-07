"""
Tes konsep OOP dan SOLID (tanpa Flask, tanpa database).
Cocok dijalankan saat presentasi:  pytest tests/test_oop_solid.py -v
"""
import pytest

from flaskr.kunjungan import Kunjungan
from flaskr.pasien import (Pasien, PasienAnak, PasienDewasa, buat_pasien,
                           daftarkan_kategori)
from flaskr.repository import (MemoriKunjunganRepository, PembacaKunjungan,
                               PenulisKunjungan)
from flaskr.services import AntreanService


def service_memori():
    repo = MemoriKunjunganRepository()
    return AntreanService(repo, repo)


# ---------------- OOP ----------------
def test_encapsulation_validasi_di_setter():
    p = Pasien("andi", 30, "L")
    assert p.nama == "Andi"
    with pytest.raises(ValueError):
        p.umur = 500
    with pytest.raises(ValueError):
        p.nama = "x"
    assert p.umur == 30                      # nilai lama tidak rusak


def test_encapsulation_status_tidak_bisa_diubah_langsung():
    k = Kunjungan(Pasien("Andi", 30, "L"), "Demam", 2)
    with pytest.raises(AttributeError):
        k.status = "SELESAI"                 # tidak ada setter
    k.panggil()
    assert k.status == Kunjungan.DIPERIKSA


def test_inheritance_dan_polymorphism():
    anak = buat_pasien("Sari", 8, "P")
    dewasa = buat_pasien("Andi", 30, "L")
    assert isinstance(anak, PasienAnak) and isinstance(anak, Pasien)
    assert isinstance(dewasa, PasienDewasa) and isinstance(dewasa, Pasien)
    # method yang sama, hasil beda
    assert anak.tampilkan_kategori() != dewasa.tampilkan_kategori()


# ---------------- SOLID ----------------
def test_S_alur_status_diatur_kunjungan():
    k = Kunjungan(Pasien("Andi", 30, "L"), "Demam", 2)
    with pytest.raises(ValueError):
        k.selesaikan("x")                    # belum dipanggil
    k.panggil()
    k.selesaikan("Flu")
    assert k.status == Kunjungan.SELESAI


def test_O_kategori_baru_tanpa_mengubah_buat_pasien():
    class PasienLansia(PasienDewasa):
        URUTAN = 2

        @classmethod
        def berlaku_untuk(cls, umur):
            return umur >= 60

        def tampilkan_kategori(self):
            return "Pasien Lansia"

    daftarkan_kategori(PasienLansia)
    assert isinstance(buat_pasien("Pak Budi", 70, "L"), PasienLansia)
    assert isinstance(buat_pasien("Andi", 30, "L"), PasienDewasa)
    assert not isinstance(buat_pasien("Andi", 30, "L"), PasienLansia)


def test_L_subclass_bisa_menggantikan_induk_dan_menjaga_janji():
    for p in (buat_pasien("Sari", 8, "P"), buat_pasien("Andi", 30, "L")):
        assert isinstance(p, Pasien)
        assert p.tampilkan_kategori()        # dipakai lewat tipe induk, tidak error
    anak = buat_pasien("Sari", 8, "P")
    with pytest.raises(ValueError):
        anak.umur = 40                       # PasienAnak tidak boleh jadi 40 tahun
    assert anak.umur == 8


def test_I_kontrak_kecil_dan_terpisah():
    assert set(PembacaKunjungan.__abstractmethods__) == {"semua", "ambil"}
    assert set(PenulisKunjungan.__abstractmethods__) == {"tambah", "perbarui"}


def test_D_service_jalan_tanpa_database():
    s = service_memori()                     # repository memori, bukan SQLite
    s.daftar_igd("Andi", 30, "L", "Sakit kepala", 3)
    s.daftar_igd("Sari", 8, "P", "Sesak napas", 1)
    s.daftar_igd("Budi", 40, "L", "Demam", 2)
    assert [k.pasien.nama for k in s.antrean()] == ["Sari", "Budi", "Andi"]

    pertama = s.panggil_berikutnya()
    assert pertama.pasien.nama == "Sari"
    s.selesaikan(pertama.id, "Asma")
    assert [k.pasien.nama for k in s.riwayat()] == ["Sari"]


def test_service_aturan_bisnis():
    s = service_memori()
    k = s.daftar_igd("Andi", 30, "L", "Demam", 2)
    with pytest.raises(ValueError):
        s.daftar_igd("andi", 30, "L", "Lagi", 2)          # masih aktif
    s.panggil_berikutnya()
    s.selesaikan(k.id, "Flu")
    baru = s.daftar_igd("Andi", 30, "L", "Batuk", 3)       # boleh lagi setelah selesai
    assert baru.pasien.id == k.pasien.id                   # pasien yang sama dipakai ulang
    s.panggil_berikutnya()                                 # kunjungan baru dipanggil
    with pytest.raises(ValueError):
        s.panggil_berikutnya()                             # antrean habis
