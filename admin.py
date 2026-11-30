
from database import get_connection
from keamanan_akun import verify_password
from validasi_input import input_teks_wajib, input_angka, validasi_pilihan

# =====================================
# LOGIN ADMIN
# =====================================

def login_admin():
    print("\n================================")
    print("          LOGIN ADMIN")
    print("================================")

    username = input("Username : ")
    password = input("Password : ")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, nama, username, password_hash, role
        FROM users
        WHERE username = %s
    """, (username,))

    admin = cur.fetchone()

    cur.close()
    conn.close()

    if admin is None:
        print("Username tidak ditemukan.")
        return None

    if admin[4] != "admin":
        print("Akun ini bukan akun Admin.")
        return None

    if not verify_password(password, admin[3]):
        print("Password salah.")
        return None

    print(f"\nSelamat datang, {admin[1]}!")
    return admin

# =====================================
# MENU UTAMA ADMIN
# =====================================

def menu_admin(admin):
    while True:
        print(f"""
================================
           MENU ADMIN
================================
Nama Admin: {admin[1]}

1. Kelola Data Gabah
2. Daftar Pesanan Masuk
3. Proses Pesanan
4. Konfirmasi Pembayaran COD
5. Logout
================================
""")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            menu_kelola_gabah()

        elif pilihan == "2":
            daftar_pesanan()

        elif pilihan == "3":
            proses_pesanan()

        elif pilihan == "4":
            konfirmasi_pembayaran()

        elif pilihan == "5":
            print("Berhasil logout.")
            break

        else:
            print("Pilihan tidak tersedia.")


# =====================================
# 1. KELOLA DATA GABAH
# =====================================

def tampilkan_gabah():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, varietas, harga_per_kg, stok
        FROM gabah
        ORDER BY id
    """)

    data = cur.fetchall()

    print("\n===== DAFTAR DATA GABAH =====")

    if not data:
        print("Belum ada data gabah.")

    for item in data:
        print(f"""
ID       : {item[0]}
Varietas : {item[1]}
Harga    : Rp{item[2]:,}
Stok     : {item[3]} kg
-----------------------------""")

    cur.close()
    conn.close()


def tambah_gabah():
    try:
        varietas = input("Nama varietas: ").strip()
        harga = int(input("Harga per kg: "))
        stok = int(input("Stok (kg): "))

        if not varietas or harga <= 0 or stok < 0:
            print("Data tidak valid.")
            return

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO gabah (varietas, harga_per_kg, stok)
            VALUES (%s, %s, %s)
        """, (varietas, harga, stok))

        conn.commit()
        cur.close()
        conn.close()

        print("Data gabah berhasil ditambahkan.")

    except ValueError:
        print("Harga dan stok harus berupa angka.")


def ubah_gabah():
    tampilkan_gabah()

    try:
        id_gabah = int(input("Masukkan ID gabah: "))
        varietas = input("Varietas baru: ").strip()
        harga = int(input("Harga baru: "))
        stok = int(input("Stok baru: "))

        if not varietas or harga <= 0 or stok < 0:
            print("Data tidak valid.")
            return

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE gabah
            SET varietas = %s,
                harga_per_kg = %s,
                stok = %s
            WHERE id = %s
        """, (varietas, harga, stok, id_gabah))

        conn.commit()

        if cur.rowcount:
            print("Data berhasil diubah.")
        else:
            print("ID gabah tidak ditemukan.")

        cur.close()
        conn.close()

    except ValueError:
        print("Input harus berupa angka.")


def hapus_gabah():
    tampilkan_gabah()

    try:
        id_gabah = int(input("Masukkan ID gabah: "))

        if input("Yakin hapus? (y/n): ").lower() != "y":
            print("Penghapusan dibatalkan.")
            return

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM gabah
            WHERE id = %s
        """, (id_gabah,))

        conn.commit()

        if cur.rowcount:
            print("Data berhasil dihapus.")
        else:
            print("ID gabah tidak ditemukan.")

        cur.close()
        conn.close()

    except ValueError:
        print("ID harus berupa angka.")
    except Exception as e:
        print("Data tidak dapat dihapus:", e)


def menu_kelola_gabah():
    while True:
        print("""
===== KELOLA DATA GABAH =====
1. Tampilkan Data
2. Tambah Data
3. Ubah Data
4. Hapus Data
5. Kembali
""")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            tampilkan_gabah()
        elif pilihan == "2":
            tambah_gabah()
        elif pilihan == "3":
            ubah_gabah()
        elif pilihan == "4":
            hapus_gabah()
        elif pilihan == "5":
            break
        else:
            print("Pilihan tidak tersedia.")


# =====================================
# 2. DAFTAR PESANAN MASUK
# =====================================

def daftar_pesanan():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT p.id, u.nama, p.varietas,
               p.jumlah_pesanan, p.total_harga,
               p.tanggal_pesanan, p.status_pesanan,
               p.status_pembayaran
        FROM pesanan p
        JOIN users u ON p.user_id = u.id
        ORDER BY p.id DESC
    """)

    data = cur.fetchall()

    print("\n===== DAFTAR PESANAN MASUK =====")

    if not data:
        print("Belum ada pesanan.")

    for p in data:
        print(f"""
ID Pesanan        : {p[0]}
Nama Pembeli      : {p[1]}
Varietas          : {p[2]}
Jumlah            : {p[3]} kg
Total Harga       : Rp{p[4]:,}
Tanggal           : {p[5]}
Status Pesanan    : {p[6]}
Status Pembayaran : {p[7]}
---------------------------------""")

    cur.close()
    conn.close()


# =====================================
# 3. PROSES PESANAN
# =====================================

def proses_pesanan():
    daftar_pesanan()

    try:
        id_pesanan = int(input("Masukkan ID pesanan: "))

        print("""
1. Diproses
2. Siap Diambil
""")

        pilihan = input("Pilih status: ")

        if pilihan == "1":
            status = "Diproses"
        elif pilihan == "2":
            status = "Siap Diambil"
        else:
            print("Pilihan tidak tersedia.")
            return

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT status_pesanan
            FROM pesanan
            WHERE id = %s
            FOR UPDATE
        """, (id_pesanan,))

        pesanan = cur.fetchone()

        if pesanan is None:
            print("Pesanan tidak ditemukan.")

        elif status == "Diproses" and pesanan[0] == "Menunggu Diproses":
            cur.execute("""
                UPDATE pesanan
                SET status_pesanan = %s
                WHERE id = %s
            """, (status, id_pesanan))
            conn.commit()
            print("Pesanan sedang diproses.")

        elif status == "Siap Diambil" and pesanan[0] == "Diproses":
            cur.execute("""
                UPDATE pesanan
                SET status_pesanan = %s
                WHERE id = %s
            """, (status, id_pesanan))
            conn.commit()
            print("Pesanan siap diambil.")

        else:
            print("Perubahan status tidak sesuai alur.")

        cur.close()
        conn.close()

    except ValueError:
        print("ID harus berupa angka.")


# =====================================
# 4. KONFIRMASI PEMBAYARAN COD
# =====================================

def konfirmasi_pembayaran():
    daftar_pesanan()

    try:
        id_pesanan = int(input("Masukkan ID pesanan: "))

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT status_pesanan, metode_pembayaran,
                   status_pembayaran
            FROM pesanan
            WHERE id = %s
            FOR UPDATE
        """, (id_pesanan,))

        pesanan = cur.fetchone()

        if pesanan is None:
            print("Pesanan tidak ditemukan.")

        elif pesanan[0] != "Siap Diambil":
            print("Pesanan belum siap diambil.")

        elif pesanan[1] != "COD":
            print("Metode pembayaran bukan COD.")

        elif pesanan[2] == "Sudah Dibayar":
            print("Pembayaran sudah dikonfirmasi.")

        else:
            konfirmasi = input(
                "Apakah pembeli sudah membayar di toko? (y/n): "
            )

            if konfirmasi.lower() == "y":
                cur.execute("""
                    UPDATE pesanan
                    SET status_pembayaran = 'Sudah Dibayar',
                        status_pesanan = 'Selesai'
                    WHERE id = %s
                """, (id_pesanan,))

                conn.commit()
                print("Pembayaran berhasil dikonfirmasi.")
                print("Pesanan selesai.")

            else:
                conn.rollback()
                print("Konfirmasi dibatalkan.")

        cur.close()
        conn.close()

    except ValueError:
        print("ID harus berupa angka.")



# =====================================
# PROGRAM UTAMA
# =====================================

def main():
    admin = login_admin()

    if admin is not None:
        menu_admin(admin)


if __name__ == "__main__":
    main()