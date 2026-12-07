# Catatan Bug dan Error - Sistem IGD Sederhana

Dokumen ini mencatat bug pada kode sebelum perbaikan, penyebabnya, perbaikannya, dan cara membuktikannya.
Skrip membandingkan kode sebelum perbaikan di root repo (`SEBELUM`) dengan kode perbaikan di folder
`perbaikan_bug_solid` (`SESUDAH`).

- **Tanggal temuan:** 29 November 2026 (audit kode menyeluruh setelah dosen meminta proses debugging didokumentasikan).
- **Cara menemukan:** membaca kode, lalu menulis skrip yang sengaja memicu kesalahan. Tes lama (minggu 12-15) hanya
  menguji jalur yang berhasil, sehingga tidak menangkap bug-bug di bawah.
- **Pelapor/verifikator:** audit dibantu Claude (AI); diverifikasi ulang oleh tim: `Muhammad Arif Rahman`.
- **Tanggal di dokumen ini adalah tanggal temuan yang sebenarnya.** Jangan diubah seolah ditemukan di minggu sebelumnya.

## Ringkasan

| ID | Tingkat | Modul | Gejala singkat | Prinsip terkait | Status |
|---|---|---|---|---|---|
| B-01 | Tinggi | `anggota4_sistem.py` (route Flask) | HTTP 500 saat selesaikan kunjungan dengan ID tidak ada | - | Diperbaiki |
| B-02 | Sedang | `anggota1` + `anggota4` | Kunjungan menampilkan data pasien lama setelah pasien diubah | - | Diperbaiki |
| B-03 | Sedang | `anggota1_pasien.py` | `PasienAnak` bisa menjadi berumur 40 tahun | **LSP** | Diperbaiki |
| B-04 | Sedang | `anggota1_pasien.py` | Ubah data menghasilkan dua pasien identik | - | Diperbaiki |
| B-05 | Rendah | `anggota3_tindakan_biaya.py` | Nomor tindakan `-1` diterima (mencatat Rontgen) | - | Diperbaiki |
| B-06 | Sedang | `anggota4_sistem.py` (JSON) | File JSON rusak/tidak lengkap = traceback mentah; tulis tidak atomik | **DIP** (terkait) | Diperbaiki |
| B-07 | Rendah | `anggota2` + `anggota4` | Kunjungan yatim dibuang diam-diam; ID kunjungan bisa kembar | - | Diperbaiki |
| B-08 | Info | Flask | Uji XSS pada input HTML: **aman**, tidak ada bug | - | Tidak perlu perbaikan |

Bukti: jalankan `python jalankan_semua_bug.py` di folder ini. Setiap bug dijalankan terhadap kode sebelum
perbaikan di root repo (`SEBELUM`, harus terlihat bug) dan kode perbaikan (`SESUDAH`, harus teratasi).

---

## B-01 - Server error saat menyelesaikan kunjungan dengan ID yang tidak ada
- **Langkah mereproduksi:** `POST /pemeriksaan/KJ-9999/selesai` (ID yang tidak ada).
- **Yang terjadi:** Flask menjawab HTTP 500 (`AttributeError: 'NoneType' object has no attribute 'status'`).
- **Seharusnya:** kembali ke halaman Pemeriksaan dengan pesan "Kunjungan tidak ditemukan."
- **Penyebab:** route `selesai` memanggil `rs.antrean.cari(id_k).status`; `cari()` mengembalikan `None`, dan
  `AttributeError` tidak ditangkap oleh `coba()` yang hanya menangkap `ValueError`.
- **Perbaikan:** `anggota4_tampilan.py`, route `selesai` memakai `try/except ValueError` sendiri.
- **Pelajaran:** jalur gagal harus ikut diuji. `tes_perbaikan.py` kini mengecek semua jalur gagal tidak menghasilkan 500.
- **Bukti:** `bug_01_selesai_id_tidak_ada.py`

## B-02 - Kunjungan masih memegang data pasien lama setelah diubah
- **Langkah:** registrasi "Andi", daftar IGD, lalu ubah nama menjadi "Budi".
- **Yang terjadi:** Antrean/Pemeriksaan/Riwayat tetap menampilkan "Andi" sampai program dijalankan ulang.
- **Penyebab:** `ManajerPasien.ubah()` sengaja membuat **objek baru** (agar kategori Anak/Dewasa ikut berubah),
  tetapi `Kunjungan.pasien` masih menunjuk objek lama.
- **Perbaikan:** `RumahSakit.ubah_pasien()` mengarahkan ulang `Kunjungan.pasien`; route Flask memakainya.
- **Bukti:** `bug_02_pasien_basi_setelah_ubah.py`

## B-03 - PasienAnak bisa berumur 40 tahun (pelanggaran LSP)
- **Langkah:** `buat_pasien("RM-0001", "Sari", 8, "P").ubah_data(umur=40)`.
- **Yang terjadi:** objek tetap bertipe `PasienAnak`, umur 40, kategori "Pasien Anak (perlu pendamping wali)".
- **Penyebab:** `PasienAnak` menjanjikan "umur < 18", tetapi setter umur milik class induk tidak mengetahuinya,
  sehingga subclass bisa memutus janjinya sendiri.
- **Perbaikan:** tiap class punya `berlaku_untuk(umur)`; setter umur menolak umur di luar kategori dan mengarahkan
  pengguna ke `ManajerPasien.ubah()` (membuat objek baru dengan kategori yang tepat).
- **Bukti:** `bug_03_lsp_pasien_anak_umur_40.py`

## B-04 - Ubah data menghasilkan pasien kembar
- **Langkah:** daftarkan "Andi 25 L" dan "Budi 30 L", lalu ubah Budi menjadi "Andi 25 L".
- **Penyebab:** pemeriksaan data ganda hanya ada di `registrasi()`.
- **Perbaikan:** dipindah ke `_cek_duplikat()` yang dipakai `registrasi()` dan `ubah()`.
- **Bukti:** `bug_04_ubah_menghasilkan_duplikat.py`

## B-05 - Nomor tindakan negatif diterima
- **Langkah:** catat tindakan dengan nomor `-1`.
- **Yang terjadi:** tindakan terakhir ("Rontgen", Rp200.000) tercatat.
- **Penyebab:** `katalog[int(indeks)]`, Python membolehkan indeks negatif.
- **Perbaikan:** `ambil_dari_katalog()` memeriksa `0 <= indeks < len(katalog)`.
- **Bukti:** `bug_05_indeks_katalog_negatif.py`

## B-06 - File data JSON rusak atau tidak lengkap
- **Keadaan:** (a) file terpotong karena program mati saat menulis, (b) kunci `"kunjungan"` hilang karena diedit tangan.
- **Yang terjadi:** `JSONDecodeError` / `KeyError` mentah.
- **Penyebab:** `muat()` langsung `json.load()`; `simpan()` menulis langsung ke file utama.
- **Perbaikan:** simpan lewat file `.tmp` lalu `os.replace()`; `muat()` melempar `DataRusakError` dengan pesan jelas;
  kunci yang hilang dianggap kosong.
- **Bukti:** `bug_06_file_json_rusak.py`

## B-07 - Kunjungan yatim dibuang diam-diam dan ID bisa kembar
- **Langkah:** JSON berisi `KJ-0001`, `KJ-0002` (pasien tidak ada), `KJ-0003`; daftarkan kunjungan baru.
- **Yang terjadi:** `KJ-0002` hilang tanpa kabar, kunjungan baru memperoleh `KJ-0003` yang sudah dipakai.
- **Penyebab:** `muat()` melewati kunjungan tanpa pasien; `buat_id()` memakai `len()+1`.
- **Perbaikan:** `muat()` melempar `DataRusakError` yang menyebut ID bermasalah; `buat_id()` memakai nomor terbesar + 1.
- **Bukti:** `bug_07_kunjungan_yatim_dan_id_kembar.py`

## B-08 - Uji XSS (bukan bug)
Nama pasien `<script>alert(1)</script>` tampil sebagai teks karena Jinja2 melakukan autoescape. Tidak ada perubahan kode.
Bukti: `bug_08_uji_xss_aman.py`.

---

## Hal yang sengaja belum diubah (diketahui, risiko rendah)
- `app.secret_key` bawaan "igd-oop-demo": sekarang bisa diganti lewat variabel lingkungan `IGD_SECRET_KEY`; untuk demo kelas dibiarkan.
- `debug=True` dan penyimpanan JSON tanpa kunci file: cukup untuk satu pengguna/demo, tidak untuk banyak pengguna bersamaan.
- `Kunjungan.selesaikan(diagnosis, total_biaya)` menerima total dari luar; saat ini hanya dipanggil oleh `LayananPemeriksaan`.
- Umur desimal (mis. 17.9) dipotong menjadi 17 oleh `int()`. Form web hanya mengirim bilangan bulat.
