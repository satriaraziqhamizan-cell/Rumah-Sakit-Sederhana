# SI IGD Sederhana - Flask + OOP + SOLID

Antrean IGD berdasarkan prioritas (Merah / Kuning / Hijau).
Fitur sengaja sedikit supaya OOP dan SOLID-nya mudah dijelaskan:
login petugas, daftar pasien IGD, ubah, panggil berikutnya, selesai + diagnosis, riwayat.

## Menjalankan
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e . pytest

flask --app flaskr init-db         # buat database (instance/flaskr.sqlite)
flask --app flaskr run --debug     # http://127.0.0.1:5000  -> Register dulu, lalu Log In

pytest                             # semua tes
pytest tests/test_oop_solid.py -v  # tes khusus OOP + SOLID (enak buat demo)
```
Mau langsung coba tanpa setup? Pakai `igd_full.py` (satu file, tanpa login): `python igd_full.py`.

## Struktur
```
flaskr/
  __init__.py     app factory
  db.py           koneksi SQLite + perintah init-db
  schema.sql      tabel user, pasien, kunjungan
  auth.py         register / login / logout (pola standar tutorial)
  igd.py          route (pengganti blog.py): hanya urusan HTTP
  pasien.py       OOP  : Pasien, PasienAnak, PasienDewasa, buat_pasien
  kunjungan.py    OOP  : Kunjungan (+ PRIORITAS)
  repository.py   kontrak penyimpanan + SQLite + Memori
  services.py     AntreanService: aturan antrean
  templates/      base, auth/, igd/ (index, create, update)
  static/style.css
tests/
  conftest.py  data.sql  test_factory.py  test_db.py  test_auth.py
  test_igd.py          tes halaman
  test_oop_solid.py    tes konsep OOP & SOLID (tanpa Flask / database)
```
Dibanding rancangan awal: `blog.py` -> `igd.py`, `templates/blog/` -> `templates/igd/`,
`test_blog.py` -> `test_igd.py`; ditambah `pasien.py`, `kunjungan.py`, `repository.py`, `services.py`.

## Peta OOP
| Konsep | Di mana | Contoh |
|---|---|---|
| Class & Object | `pasien.py`, `kunjungan.py` | `Pasien`, `Kunjungan` |
| Encapsulation | `pasien.py`, `kunjungan.py` | `__nama`, `__umur`, `__status` private; validasi di setter; status hanya berubah lewat `panggil()` / `selesaikan()` |
| Inheritance | `pasien.py` | `PasienAnak`, `PasienDewasa` mewarisi `Pasien` |
| Polymorphism | `pasien.py` | `tampilkan_kategori()` beda isi di tiap turunan (terlihat di kolom Kategori) |

## Peta SOLID
| Prinsip | Di mana | Penjelasan singkat |
|---|---|---|
| **S** Single Responsibility | `pasien` / `kunjungan` / `repository` / `services` / `igd` | Model = data & aturan objek, repository = simpan data, service = aturan antrean, route = HTTP. Tidak ada SQL di route, tidak ada HTML di service |
| **O** Open/Closed | `pasien.py` `daftarkan_kategori()` | Kategori baru (mis. `PasienLansia`) = subclass + daftar. `buat_pasien()` tidak diedit. Dibuktikan di `test_O_...` |
| **L** Liskov Substitution | `pasien.py` setter `umur` | `PasienAnak` tidak boleh jadi 40 tahun, jadi subclass bisa menggantikan `Pasien` dengan aman. `test_L_...` |
| **I** Interface Segregation | `repository.py` | Dua kontrak kecil: `PembacaKunjungan` (semua, ambil) dan `PenulisKunjungan` (tambah, perbarui). `test_I_...` |
| **D** Dependency Inversion | `services.py` + `repository.py` | `AntreanService` menerima kontrak lewat constructor, tidak tahu SQLite. Dirakit di `igd.layanan()`. Bukti: `test_D_...` jalan tanpa database (`MemoriKunjunganRepository`) |

## Pembagian tugas (tetap mengikuti Anggota 1-4 yang lama)
| Anggota | Tanggung jawab | File |
|---|---|---|
| 1 | Pasien | `flaskr/pasien.py` |
| 2 | Kunjungan dan antrean | `flaskr/kunjungan.py`, `flaskr/services.py` |
| 3 | Penyimpanan data + tes | `flaskr/repository.py`, `flaskr/db.py`, `flaskr/schema.sql`, `tests/test_db.py`, `tests/test_oop_solid.py` |
| 4 | Sistem, tampilan, integrasi | `flaskr/__init__.py`, `auth.py`, `igd.py`, `templates/`, `static/`, `tests/conftest.py`, `data.sql`, `test_factory.py`, `test_auth.py`, `test_igd.py`, `pyproject.toml`, `MANIFEST.in`, `README.md`, `igd_full.py` |

## Alur demo (presentasi)
1. Daftar 3 pasien dengan prioritas berbeda -> antrean tampil urut Merah, Kuning, Hijau.
2. Klik **Panggil berikutnya** -> status MENUNGGU -> DIPERIKSA.
3. Isi diagnosis, **Selesai** -> masuk Riwayat.
4. Ubah umur pasien dari 30 ke 12 -> kategori berubah jadi Pasien Anak (polymorphism + factory).
5. Jalankan `pytest tests/test_oop_solid.py -v` -> tunjukkan tiap prinsip lulus.

Catatan: prioritas hanya simulasi pembelajaran, bukan penilaian medis.
