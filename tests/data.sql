INSERT INTO user (username, password)
VALUES
  ('test', 'scrypt:32768:8:1$4XggbJjWt2Y5UZIw$3000a20b329118ae603998ae13ba3f51e5c81cb4c69d9380b90748725f184ff4a833df741f9c2b4e8e301b0333e29a695de4f6c549dbc3dd7161dc6f39ed617b'),
  ('other', 'scrypt:32768:8:1$YT2cJIBaTnu8hm3Q$cbd7c965270c3f3652d31f09b7a2e6fefd0eab5fabc1a6c87abd45eee3724e29de226bf0902b79175383e6e4e70a1d75ece226eb01e17e51fdb8a005207e4cc2');

INSERT INTO pasien (nama, umur, jenis_kelamin)
VALUES
  ('Andi', 30, 'L'),
  ('Sari', 8, 'P');

INSERT INTO kunjungan (pasien_id, keluhan, prioritas, nomor_antrean, status, diagnosis, waktu_daftar)
VALUES
  (1, 'Nyeri dada', 3, 1, 'MENUNGGU', '', '2026-01-01 08:00'),
  (2, 'Demam tinggi', 2, 2, 'MENUNGGU', '', '2026-01-01 08:05');
