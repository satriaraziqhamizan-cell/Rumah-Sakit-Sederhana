# Sistem Informasi Pelayanan IGD Sederhana (Python OOP)

Proyek akhir mata kuliah Pemrograman Berorientasi Objek.
Python + Flask (tampilan) + JSON (penyimpanan data).

## Isi folder
| File | Keterangan |
|---|---|
| `igd_full.py` | Versi LENGKAP dalam 1 file (gabungan semua modul), langsung jalan |
| `main_cli.py` | Menu teks tanpa Flask |
| `demo_*.py`, `tes_*.py` | Skrip uji tiap tahap |
| `anggota1_pasien.py` | Anggota 1 - Pasien, PasienAnak, PasienDewasa, ManajerPasien |
| `anggota2_kunjungan_antrean.py` | Anggota 2 - Kunjungan, Antrean |
| `anggota3_tindakan_biaya.py` | Anggota 3 - Tindakan, LayananPemeriksaan |
| `anggota4_sistem.py` | Anggota 4 - RumahSakit, PenyimpananJSON, Flask, integrasi |

## Cara menjalankan
```bash
pip install -r requirements.txt

# Versi 1 file
python igd_full.py          # buka http://127.0.0.1:5000

# Versi dibagi per modul
python anggota4_sistem.py   # buka http://127.0.0.1:5000
```

## Konsep OOP
| Konsep | Lokasi |
|---|---|
| Class & Object | `Pasien`, `Kunjungan`, `Tindakan`, `Antrean`, `RumahSakit` |
| Encapsulation | atribut private `__nama`, `__umur`, `__biaya`, `__status` + property/setter validasi |
| Inheritance | `PasienAnak`, `PasienDewasa` mewarisi `Pasien` |
| Polymorphism | `tampilkan_kategori()` berbeda di tiap class turunan |
| Relasi antarobjek | Kunjungan memiliki Pasien & Tindakan; Antrean mengelola Kunjungan; RumahSakit mengelola semuanya |

## Alur demo
1. Data Pasien -> daftarkan "Andi" (otomatis `RM-0001`)
2. Pendaftaran IGD -> pilih pasien, isi keluhan & prioritas
3. Antrean IGD -> klik "Panggil Berikutnya" (prioritas terdekat dulu)
4. Pemeriksaan -> catat tindakan (biaya terhitung otomatis)
5. Isi diagnosis -> Selesaikan Kunjungan
6. Riwayat -> lihat total biaya

Catatan: prioritas & biaya hanyalah simulasi pembelajaran.
