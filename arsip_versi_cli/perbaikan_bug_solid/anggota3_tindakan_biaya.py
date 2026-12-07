"""
=====================================================================
MODUL ANGGOTA 3 - PEMERIKSAAN, TINDAKAN, DAN BIAYA
=====================================================================
Tanggung jawab:
  - Class Tindakan (nama, keterangan, biaya)
  - Class LayananPemeriksaan: katalog tindakan, mencatat tindakan ke
    kunjungan, menghitung total biaya, menyelesaikan kunjungan

Konsep OOP di modul ini:
  - Class & Object : Tindakan "Pemasangan Infus" = 1 objek
  - Encapsulation  : biaya bersifat private, divalidasi di setter
  - Interaksi objek: LayananPemeriksaan memakai objek Kunjungan (Anggota 2)

Catatan: biaya hanya simulasi, TIDAK ada pembayaran online.
"""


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
