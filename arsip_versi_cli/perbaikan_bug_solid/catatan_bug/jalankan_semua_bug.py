import glob, os, subprocess, sys

ini = os.path.dirname(os.path.abspath(__file__))
sebelum = os.path.abspath(os.path.join(ini, "..", ".."))
sesudah = os.path.abspath(os.path.join(ini, ".."))


def jalan(skrip, folder_kode):
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([folder_kode, ini]), PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, skrip], cwd=folder_kode, env=env, capture_output=True, text=True)
    teks = (r.stdout.strip().splitlines() or [r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "(tanpa keluaran)"])[-1]
    return r.returncode, teks


ada_lama = os.path.isdir(sebelum)
if not ada_lama:
    print("Catatan: folder kode SEBELUM di root repo tidak ditemukan, kolom SEBELUM dilewati.\n")
gagal = 0
for skrip in sorted(glob.glob(os.path.join(ini, "bug_*.py"))):
    print("=" * 78)
    print(os.path.basename(skrip))
    if ada_lama:
        kode, teks = jalan(skrip, sebelum)
        print("  SEBELUM (root repo):", teks)
    kode, teks = jalan(skrip, sesudah)
    print("  SESUDAH (perbaikan):", teks)
    gagal += kode
print("=" * 78)
print("SEMUA BUG TERATASI" if gagal == 0 else f"MASIH ADA {gagal} BUG DI KODE PERBAIKAN")
sys.exit(1 if gagal else 0)
