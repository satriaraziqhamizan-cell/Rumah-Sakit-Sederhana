DROP TABLE IF EXISTS kunjungan;
DROP TABLE IF EXISTS pasien;
DROP TABLE IF EXISTS user;

CREATE TABLE user (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL
);

CREATE TABLE pasien (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nama TEXT NOT NULL,
  umur INTEGER NOT NULL,
  jenis_kelamin TEXT NOT NULL
);

CREATE TABLE kunjungan (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  pasien_id INTEGER NOT NULL REFERENCES pasien (id),
  keluhan TEXT NOT NULL,
  prioritas INTEGER NOT NULL,
  nomor_antrean INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'MENUNGGU',
  diagnosis TEXT NOT NULL DEFAULT '',
  waktu_daftar TEXT NOT NULL
);

CREATE INDEX idx_kunjungan_status ON kunjungan (status);
CREATE INDEX idx_kunjungan_pasien ON kunjungan (pasien_id);
