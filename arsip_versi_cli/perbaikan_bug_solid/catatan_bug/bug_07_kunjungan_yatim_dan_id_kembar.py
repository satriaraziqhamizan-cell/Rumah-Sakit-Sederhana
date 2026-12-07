"""
BUG B-07 - Kunjungan yang pasiennya tidak ada dibuang diam-diam, lalu ID kunjungan bisa kembar
---------------------------------------------------------------------------------------------
KAMI MENEMUKAN: bila data_igd.json berisi kunjungan KJ-0002 yang merujuk RM yang tidak ada,
muat() melewatinya tanpa kabar (data hilang permanen saat simpan berikutnya). Karena buat_id()
memakai len()+1, kunjungan baru berikutnya memperoleh ID "KJ-0003" yang SUDAH dipakai.
PENYEBAB : (1) muat() memakai `if pasien is not None` tanpa peringatan; (2) buat_id() menghitung
           jumlah data, bukan nomor terbesar.
PERBAIKAN: muat() melempar DataRusakError yang menyebut ID kunjungan bermasalah; buat_id()
           memakai nomor terbesar + 1.
"""
import json
from _umum import berkas_sementara, selesai
from anggota4_sistem import RumahSakit

def kj(id_, rm, status):
    return {"id": id_, "no_rm": rm, "keluhan": "x", "prioritas": 3, "nomor_antrean": int(id_[-1]),
            "waktu_daftar": "2026-11-29 08:00", "status": status, "diagnosis": "-",
            "total_biaya": 0, "tindakan": []}

pasien = [{"no_rm": f"RM-000{i}", "nama": n, "umur": 20 + i, "jenis_kelamin": "L"}
          for i, n in [(1, "Andi"), (2, "Budi"), (3, "Candra"), (4, "Deni")]]
berkas = berkas_sementara()
json.dump({"pasien": pasien, "kunjungan": [kj("KJ-0001", "RM-0001", "SELESAI"),
                                            kj("KJ-0002", "RM-0099", "MENUNGGU"),      # yatim
                                            kj("KJ-0003", "RM-0003", "SELESAI")]},
          open(berkas, "w"))
try:
    rs = RumahSakit(berkas)
except Exception as e:
    selesai(False, f"ditolak dengan pesan: {e}")
baru = rs.daftar_igd("RM-0004", "demam", 3)
ids = [k.id for k in rs.daftar_kunjungan]
selesai(len(ids) != len(set(ids)), f"ID kunjungan sekarang: {ids}")
