"""Bantuan kecil untuk skrip bug_XX. Tidak perlu dibaca untuk memahami bug-nya."""
import os, sys, tempfile
from pathlib import Path

# Folder kode yang diuji dipilih lewat PYTHONPATH oleh jalankan_semua_bug.py
# (root repo = SEBELUM perbaikan, perbaikan_bug_solid = SESUDAH perbaikan).
sys.path.insert(0, os.getcwd())


def berkas_sementara(nama="uji.json"):
    return os.path.join(tempfile.mkdtemp(), nama)


def selesai(bug_masih_ada, ringkasan):
    """Keluar dengan kode 1 bila bug masih terlihat, 0 bila sudah teratasi."""
    print(("BUG TERLIHAT  : " if bug_masih_ada else "SUDAH TERATASI: ") + ringkasan)
    sys.exit(1 if bug_masih_ada else 0)
