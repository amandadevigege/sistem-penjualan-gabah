from admin import main as menu_admin
from pembeli import main as menu_pembeli
from pembeli import register as register_pembeli

def menu_utama():
    while True:
        print("\n=== SISTEM PENJUALAN GABAH ===")
        print("1. Login Admin")
        print("2. Login Pembeli")
        print("3. Register Pembeli")
        print("0. Keluar")

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            menu_admin()
        elif pilihan == "2":
            menu_pembeli()
        elif pilihan == "3":
            register_pembeli()
        elif pilihan == "0":
            print("Terima kasih telah menggunakan aplikasi.")
            break
        else:
            print("Pilihan tidak tersedia. Silakan coba lagi.")


# Bagian ini diletakkan di akhir berkas, setelah semua fungsi didefinisikan.
if __name__ == "__main__":
    menu_utama()