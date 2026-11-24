# Sistem IGD Sederhana (Python OOP)

## Progres Minggu 12

**Manajemen Data Pasien (Anggota 1)**

- Pengelolaan data pasien.
- Class dan objek Pasien.
- Pengelolaan identitas pasien.

## Progres Minggu 13

**Kunjungan, Antrean, Tindakan & Biaya (Anggota 2 & 3)**

- `Kunjungan`: status private dan relasi ke Pasien serta Tindakan.
- `Antrean`: pengelolaan antrean berdasarkan prioritas.
- `Tindakan`: pengelolaan biaya tindakan.
- `LayananPemeriksaan`: katalog tindakan, perhitungan total biaya, dan penyelesaian kunjungan.

## Progres Minggu 14

**Integrasi: RumahSakit + Penyimpanan JSON (Anggota 4)**

- `PenyimpananJSON` untuk menyimpan dan membaca data dalam format JSON.
- `RumahSakit` menggabungkan seluruh modul sistem IGD.
- `main_cli.py` menyediakan menu teks untuk registrasi, antrean, tindakan, dan laporan.
- `tes_minggu14.py` untuk pengujian integrasi dan persistensi JSON.

## Cara Menjalankan

Menjalankan demo Minggu 12:

```bash
python demo_minggu12.py
```

Menjalankan demo Minggu 13:

```bash
python demo_minggu13.py
```

Menjalankan pengujian Minggu 14:

```bash
python tes_minggu14.py
```

Menjalankan aplikasi CLI:

```bash
python main_cli.py
```