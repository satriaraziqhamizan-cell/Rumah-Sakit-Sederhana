"""Menu teks (tanpa Flask) untuk menjalankan sistem IGD - minggu 14."""
from anggota4_sistem import RumahSakit
from anggota2_kunjungan_antrean import PRIORITAS

rs = RumahSakit("data_igd.json")


def rp(x):
    return "Rp" + f"{x:,}".replace(",", ".")


def menu():
    print("\n=== SISTEM IGD SEDERHANA ===")
    for no, teks in enumerate(["Registrasi pasien", "Cari / lihat pasien", "Daftar IGD",
                               "Lihat antrean", "Panggil berikutnya", "Catat tindakan",
                               "Selesaikan kunjungan", "Laporan", "Keluar"], 1):
        print(f"{no}. {teks}")


def jalankan():
    while True:
        menu()
        pilih = input("Pilih: ").strip()
        try:
            if pilih == "1":
                p = rs.registrasi(input("Nama: "), input("Umur: "), input("JK (L/P): "))
                print("Terdaftar:", p.tampilkan_data())
            elif pilih == "2":
                for p in rs.cari_pasien(input("Kata kunci (kosong=semua): ")):
                    print(p.tampilkan_data())
            elif pilih == "3":
                for k, v in PRIORITAS.items():
                    print(f"  {k} = {v}")
                k = rs.daftar_igd(input("No RM: "), input("Keluhan: "), input("Prioritas: "))
                print("Masuk antrean:", k.tampilkan_kunjungan())
            elif pilih == "4":
                for k in rs.antrean.tampilkan_antrean():
                    print(k.tampilkan_kunjungan())
            elif pilih == "5":
                print("Dipanggil:", rs.panggil_berikutnya().tampilkan_kunjungan())
            elif pilih == "6":
                for i, t in enumerate(rs.layanan.katalog):
                    print(f"  {i}. {t.tampilkan_tindakan()}")
                t = rs.catat_tindakan(input("ID kunjungan: "), input("Nomor tindakan: "))
                print("Dicatat:", t.tampilkan_tindakan())
            elif pilih == "7":
                print("Total biaya:", rp(rs.selesaikan(input("ID kunjungan: "), input("Diagnosis: "))))
            elif pilih == "8":
                print(rs.laporan())
            elif pilih == "9":
                break
        except ValueError as e:
            print("Gagal:", e)


if __name__ == "__main__":
    jalankan()
