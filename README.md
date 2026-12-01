# Sistem Informasi Pelayanan IGD Sederhana (Python OOP)

Proyek akhir mata kuliah Pemrograman Berorientasi Objek.
Python + Flask (tampilan) + JSON (penyimpanan data).

## Isi folder
| File | Keterangan |
|---|---|
| `data_pasien.py` | Data, registrasi, pencarian, dan pengelolaan pasien |
| `kunjungan_antrean.py` | Kunjungan IGD dan pengelolaan antrean |
| `tindakan_pemeriksaan.py` | Tindakan pemeriksaan dan perhitungan biaya |
| `aplikasi_igd.py` | Integrasi sistem, penyimpanan JSON, dan tampilan Flask |
| `main_cli.py` | Menu teks tanpa Flask |
| `tes_minggu14.py`, `tes_minggu15.py` | Skrip uji aplikasi |
| `demo_minggu12.py`, `demo_minggu13.py` | Skrip demo tiap tahap |

## Cara menjalankan
```bash
pip install -r requirements.txt
python aplikasi_igd.py
```

Buka http://127.0.0.1:5000 di browser.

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
