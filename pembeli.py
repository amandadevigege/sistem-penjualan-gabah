from database import get_connection
from keamanan_akun import hash_password, verify_password
from validasi_input import input_teks_wajib, input_angka, validasi_pilihan


# ==========================================
# REGISTRASI PEMBELI
# ==========================================

def register():
    print("\n================================")
    print("       REGISTRASI PEMBELI")
    print("================================")

    nama = input("Nama lengkap : ").strip()
    username = input("Username     : ").strip()
    password = input("Password     : ").strip()

    if not nama or not username or not password:
        print("Semua data wajib diisi!")
        return

    conn = get_connection()

    if conn is None:
        return

    cur = conn.cursor()

    try:
        password_hash = hash_password(password)

        cur.execute("""
            INSERT INTO users (nama, username, password_hash, role)
            VALUES (%s, %s, %s, 'pembeli')
        """, (nama, username, password_hash))

        conn.commit()
        print("\nRegistrasi berhasil!")

    except Exception as error:
        conn.rollback()
        print("Registrasi gagal. Username mungkin sudah digunakan.")
        print("Keterangan:", error)

    finally:
        cur.close()
        conn.close()


# ==========================================
# LOGIN PEMBELI
# ==========================================

def login_pembeli():
    print("\n================================")
    print("          LOGIN PEMBELI")
    print("================================")

    username = input("Username : ").strip()
    password = input("Password : ").strip()

    conn = get_connection()

    if conn is None:
        return None

    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT id, nama, username, password_hash, role
            FROM users
            WHERE username = %s
        """, (username,))

        pembeli = cur.fetchone()

    except Exception as error:
        print("Terjadi kesalahan:", error)
        return None

    finally:
        cur.close()
        conn.close()

    if pembeli is None:
        print("Username tidak ditemukan!")
        return None

    if pembeli[4] != "pembeli":
        print("Akun ini bukan akun pembeli!")
        return None

    if not verify_password(password, pembeli[3]):
        print("Password salah!")
        return None

    print(f"\nSelamat datang, {pembeli[1]}!")
    return pembeli


# ==========================================
# MENAMPILKAN DAFTAR GABAH
# ==========================================

def tampilkan_gabah():
    conn = get_connection()

    if conn is None:
        return

    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT id, varietas, harga_per_kg, stok
            FROM gabah
            ORDER BY id
        """)

        data_gabah = cur.fetchall()

        print("\n==============================================")
        print("             DAFTAR GABAH")
        print("==============================================")

        if not data_gabah:
            print("Belum ada data gabah.")
            return

        print(f"{'ID':<5}{'VARIETAS':<20}{'HARGA/KG':<15}{'STOK':<10}")
        print("----------------------------------------------")

        for gabah in data_gabah:
            print(
                f"{gabah[0]:<5}"
                f"{gabah[1]:<20}"
                f"Rp{gabah[2]:<13,}"
                f"{gabah[3]:<10}"
            )

    except Exception as error:
        print("Gagal menampilkan data:", error)

    finally:
        cur.close()
        conn.close()


# ==========================================
# PEMBELI MEMBELI GABAH
# ==========================================

def beli_gabah(pembeli):
    tampilkan_gabah()

    print("\n================================")
    print("           BELI GABAH")
    print("================================")

    try:
        id_gabah = int(input("Masukkan ID gabah : "))
        jumlah = int(input("Jumlah pembelian (kg) : "))

        if jumlah <= 0:
            print("Jumlah pembelian harus lebih dari 0!")
            return

    except ValueError:
        print("Masukkan angka yang valid!")
        return

    conn = get_connection()

    if conn is None:
        return

    cur = conn.cursor()

    try:
        # Mengunci data stok selama transaksi berlangsung
        cur.execute("""
            SELECT varietas, harga_per_kg, stok
            FROM gabah
            WHERE id = %s
            FOR UPDATE
        """, (id_gabah,))

        gabah = cur.fetchone()

        if gabah is None:
            print("Gabah tidak ditemukan!")
            conn.rollback()
            return

        varietas = gabah[0]
        harga = gabah[1]
        stok = gabah[2]

        if jumlah > stok:
            print(f"Stok tidak mencukupi. Stok tersedia: {stok} kg")
            conn.rollback()
            return

        total_harga = harga * jumlah

        print("\n================================")
        print("        RINCIAN PESANAN")
        print("================================")
        print("Varietas       :", varietas)
        print("Harga per kg   : Rp", format(harga, ","))
        print("Jumlah         :", jumlah, "kg")
        print("Total harga    : Rp", format(total_harga, ","))
        print("Pembayaran     : COD")
        print("================================")

        konfirmasi = input("Konfirmasi pesanan? (y/n): ").strip().lower()

        if konfirmasi != "y":
            print("Pesanan dibatalkan.")
            conn.rollback()
            return

        # Menyimpan pesanan
        cur.execute("""
            INSERT INTO pesanan (
                user_id,
                gabah_id,
                tanggal_pesanan,
                varietas,
                harga_per_kg,
                jumlah_pesanan,
                total_harga,
                status_pesanan,
                metode_pembayaran,
                status_pembayaran
            )
            VALUES (
                %s, %s, CURRENT_DATE, %s, %s, %s, %s,
                'Menunggu Diproses', 'COD', 'Belum Dibayar'
            )
            RETURNING id
        """, (
            pembeli[0],
            id_gabah,
            varietas,
            harga,
            jumlah,
            total_harga
        ))

        id_pesanan = cur.fetchone()[0]

        # Mengurangi stok gabah
        cur.execute("""
            UPDATE gabah
            SET stok = stok - %s
            WHERE id = %s
        """, (jumlah, id_gabah))

        conn.commit()

        print("\nPesanan berhasil dibuat!")
        print("ID Pesanan       :", id_pesanan)
        print("Status Pesanan   : Menunggu Diproses")
        print("Status Pembayaran: Belum Dibayar")
        print("Silakan datang ke toko untuk mengambil dan membayar pesanan.")

    except Exception as error:
        conn.rollback()
        print("Pesanan gagal dibuat:", error)

    finally:
        cur.close()
        conn.close()


# ==========================================
# STATUS PESANAN DAN PEMBAYARAN
# ==========================================

def status_pesanan_dan_pembayaran(pembeli):
    conn = get_connection()

    if conn is None:
        return

    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT id, varietas, jumlah_pesanan, total_harga,
                   status_pesanan, metode_pembayaran, status_pembayaran
            FROM pesanan
            WHERE user_id = %s
            ORDER BY id DESC
        """, (pembeli[0],))

        pesanan = cur.fetchall()

        print("\n================================")
        print("       STATUS PESANAN")
        print("================================")

        if not pesanan:
            print("Kamu belum memiliki pesanan.")
            return

        for data in pesanan:
            print("--------------------------------")
            print("ID Pesanan        :", data[0])
            print("Varietas          :", data[1])
            print("Jumlah            :", data[2], "kg")
            print("Total Harga       : Rp", format(data[3], ","))
            print("Status Pesanan    :", data[4])
            print("Metode Pembayaran :", data[5])
            print("Status Pembayaran :", data[6])

    except Exception as error:
        print("Gagal mengambil status:", error)

    finally:
        cur.close()
        conn.close()


# ==========================================
# RIWAYAT PEMBELIAN
# ==========================================

def riwayat_pembelian(pembeli):
    conn = get_connection()

    if conn is None:
        return

    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT id, tanggal_pesanan, varietas,
                   harga_per_kg, jumlah_pesanan, total_harga
            FROM pesanan
            WHERE user_id = %s
            ORDER BY id DESC
        """, (pembeli[0],))

        riwayat = cur.fetchall()

        print("\n================================")
        print("       RIWAYAT PEMBELIAN")
        print("================================")

        if not riwayat:
            print("Belum ada riwayat pembelian.")
            return

        for data in riwayat:
            print("--------------------------------")
            print("ID Pesanan    :", data[0])
            print("Tanggal       :", data[1])
            print("Varietas      :", data[2])
            print("Harga per kg  : Rp", format(data[3], ","))
            print("Jumlah        :", data[4], "kg")
            print("Total Harga   : Rp", format(data[5], ","))

    except Exception as error:
        print("Gagal mengambil riwayat:", error)

    finally:
        cur.close()
        conn.close()


# ==========================================
# MENU PEMBELI
# ==========================================

def menu_pembeli(pembeli):
    while True:
        print("\n================================")
        print("           MENU PEMBELI")
        print("================================")
        print("1. Lihat Daftar Gabah")
        print("2. Beli Gabah")
        print("3. Status Pesanan dan Pembayaran")
        print("4. Riwayat Pembelian")
        print("5. Logout")
        print("================================")

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            tampilkan_gabah()

        elif pilihan == "2":
            beli_gabah(pembeli)

        elif pilihan == "3":
            status_pesanan_dan_pembayaran(pembeli)

        elif pilihan == "4":
            riwayat_pembelian(pembeli)

        elif pilihan == "5":
            print("Berhasil logout.")
            break

        else:
            print("Pilihan tidak tersedia!")


# ==========================================
# MENU UTAMA PEMBELI
# ==========================================

def main():
    while True:
        print("\n================================")
        print("          MENU PEMBELI")
        print("================================")
        print("1. Login Pembeli")
        print("2. Registrasi Pembeli")
        print("0. Kembali")
        print("================================")

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            pembeli = login_pembeli()

            if pembeli is not None:
                menu_pembeli(pembeli)

        elif pilihan == "2":
            register()

        elif pilihan == "0":
            break

        else:
            print("Pilihan tidak tersedia!")


if __name__ == "__main__":
    main()