"""Demo & tes minggu 12 - modul Data Pasien (Anggota 1)."""
from anggota1_pasien import ManajerPasien, PasienAnak, PasienDewasa

m = ManajerPasien()
andi = m.registrasi("andi", 25, "L")
sari = m.registrasi("sari", 8, "P")
print(andi.tampilkan_data())
print(sari.tampilkan_data())

assert andi.no_rm == "RM-0001" and sari.no_rm == "RM-0002"
assert isinstance(andi, PasienDewasa) and isinstance(sari, PasienAnak)   # inheritance
assert andi.tampilkan_kategori() != sari.tampilkan_kategori()            # polymorphism

for data in [("andi", 25, "L"), ("X", 20, "L"), ("Budi", 200, "L"), ("Budi", 20, "Z")]:
    try:
        m.registrasi(*data)
        raise SystemExit(f"Seharusnya ditolak: {data}")
    except ValueError as e:
        print("Ditolak:", e)

assert len(m.cari("sar")) == 1 and len(m.cari("RM-0001")) == 1
m.ubah("RM-0002", umur=30)
assert isinstance(m.get("RM-0002"), PasienDewasa)                        # kategori ikut berubah
print("MINGGU 12: SEMUA TES LULUS")
