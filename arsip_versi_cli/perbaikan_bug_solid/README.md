# Sistem Informasi Pelayanan IGD Sederhana (Python OOP) - Perbaikan Bug dan SOLID

Proyek akhir mata kuliah Pemrograman Berorientasi Objek.
Python + Flask (tampilan) + JSON (penyimpanan data).



## Isi folder
| File / folder | Keterangan |
|---|---|
| `catatan_bug/` | **Dokumentasi bug**: `CATATAN_BUG.md`, skrip bukti `bug_01..08`, `jalankan_semua_bug.py`, template laporan bug |
| `tes_perbaikan.py` | Tes perbaikan bug, OCP (kategori baru), DIP (penyimpanan memori), semua jalur gagal Flask |
| `igd_full.py` | Versi lengkap 1 file (sudah memuat perbaikan) |
| `anggota1_pasien.py` | Anggota 1 - Pasien, PasienAnak, PasienDewasa, ManajerPasien (+ registry kategori) |
| `anggota2_kunjungan_antrean.py` | Anggota 2 - Kunjungan, Antrean |
| `anggota3_tindakan_biaya.py` | Anggota 3 - Tindakan, LayananPemeriksaan |
| `anggota4_sistem.py` | Anggota 4 - RumahSakit, Penyimpanan (abstraksi), PenyimpananJSON, PenyimpananMemori |
| `anggota4_tampilan.py` | Anggota 4 - Flask + template HTML (dipisah dari `anggota4_sistem.py`) |
| `main_cli.py`, `demo_*.py`, `tes_*.py` | Menu teks, demo, dan tes tiap tahap (tidak diubah) |

## Cara menjalankan
```bash
pip install -r requirements.txt

python anggota4_sistem.py      # web: http://127.0.0.1:5000  (atau: python igd_full.py)
python main_cli.py             # menu teks

# tes
python demo_minggu12.py
python demo_minggu13.py
python tes_minggu14.py
python tes_minggu15.py
python tes_perbaikan.py         # perbaikan bug + SOLID

# bukti bug sebelum vs sesudah (kode SEBELUM di root repo)
cd catatan_bug
python jalankan_semua_bug.py
```

## Ringkasan perubahan
| ID | Perbaikan |
|---|---|
| B-01 | Route "selesaikan" tidak lagi HTTP 500 untuk ID yang tidak ada |
| B-02 | Data pasien di kunjungan ikut diperbarui saat pasien diubah |
| B-03 | `PasienAnak`/`PasienDewasa` menjaga janji kategorinya (LSP) |
| B-04 | Ubah data menolak duplikat |
| B-05 | Nomor tindakan negatif ditolak |
| B-06 | Simpan JSON atomik, pesan jelas bila file rusak |
| B-07 | Kunjungan yatim tidak dibuang diam-diam, ID kunjungan tidak kembar |
| SOLID | Tampilan dipisah (SRP), registry kategori (OCP), abstraksi `Penyimpanan` + injeksi (DIP) |

Skrip bukti membandingkan kode sebelum perbaikan di root repo dengan kode hasil perbaikan di folder ini.

Catatan: prioritas & biaya hanyalah simulasi pembelajaran.
