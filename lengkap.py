import psycopg2

def get_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="basisdataC",
            dbname="SISTEM_PENJUALAN_GABAH"
        )

        return conn

    except Exception as error:
        print("Koneksi database gagal:", error)
        return None


# Tes koneksi database
conn = get_connection()

if conn is not None:
    print("Berhasil terhubung ke PostgreSQL!")
    conn.close()

if __name__ == "__main__":
    conn = get_connection()

    if conn:
        print("Berhasil terhubung ke PostgreSQL!")
        conn.close()

# ==========================================
# VALIDASI INPUT TEKS
# ==========================================

def input_teks_wajib(pesan):
    while True:
        nilai = input(pesan).strip()

        if nilai == "":
            print("Input tidak boleh kosong!")
        else:
            return nilai


# ==========================================
# VALIDASI INPUT ANGKA
# ==========================================

def input_angka(pesan, nilai_minimum=1):
    while True:
        try:
            nilai = int(input(pesan))

            if nilai < nilai_minimum:
                print(f"Nilai minimal adalah {nilai_minimum}!")
            else:
                return nilai

        except ValueError:
            print("Masukkan angka yang valid!")


# ==========================================
# VALIDASI PILIHAN MENU
# ==========================================

def validasi_pilihan(pesan, pilihan_valid):
    while True:
        pilihan = input(pesan).strip()

        if pilihan in pilihan_valid:
            return pilihan
        else:
            print("Pilihan tidak tersedia!")

import hashlib
import secrets
import hmac


def hash_password(password):
    salt = secrets.token_hex(16)

    hasil = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    )

    return salt + ":" + hasil.hex()


def verify_password(password, password_hash):
    try:
        salt, hash_asli = password_hash.split(":")

        hasil = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100000
        )

        return hmac.compare_digest(
            hasil.hex(),
            hash_asli
        )

    except (ValueError, AttributeError):
        return False

from database import get_connection
from keamanan_akun import hash_password

def buat_admin():
    nama = input("Nama Admin: ").strip()
    username = input("Username: ").strip()
    password = input("Password: ")

    if not nama or not username or not password:
        print("Semua data harus diisi!")
        return

    conn = get_connection()

    if conn is None:
        return

    cur = None

    try:
        cur = conn.cursor()

        cur.execute(
            "SELECT id FROM users WHERE username = %s",
            (username,)
        )

        if cur.fetchone():
            print("Username sudah digunakan!")
            return

        password_hash = hash_password(password)

        cur.execute("""
            INSERT INTO users
            (nama, username, password_hash, role)
            VALUES (%s, %s, %s, 'admin')
        """, (nama, username, password_hash))

        conn.commit()
        print("Akun Admin berhasil dibuat!")

    except Exception as error:
        conn.rollback()
        print("Gagal membuat akun:", error)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


if __name__ == "__main__":
    buat_admin()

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

from admin import main as menu_admin
from pembeli import main as menu_pembeli
from pembeli import register as register_pembeli

def tampilkan_header():
    print()
    print("╔" + "═" * 72 + "╗")
    print("║" + " " * 72 + "║")
    print("║" + "       ✦ ✦ ✦  SISTEM INFORMASI GABAH  ✦ ✦ ✦       " + " " * 20 + "║")
    print("║" + " " * 72 + "║")
    print("║" + "  ███████╗ ██╗  ██████╗  █████╗ ██████╗             " + " " * 19 + "║")
    print("║" + "  ██╔════╝ ██║ ██╔════╝ ██╔══██╗██╔══██╗            " + " " * 19 + "║")
    print("║" + "  ███████╗ ██║ ██║  ███╗███████║██████╔╝            " + " " * 19 + "║")
    print("║" + "  ╚════██║ ██║ ██║   ██║██╔══██║██╔═══╝             " + " " * 19 + "║")
    print("║" + "  ███████║ ██║ ╚██████╔╝██║  ██║██║                 " + " " * 19 + "║")
    print("║" + "  ╚══════╝ ╚═╝  ╚═════╝ ╚═╝  ╚═╝╚═╝                 " + " " * 19 + "║")
    print("║" + " " * 72 + "║")
    print("║" + "       PENGELOLAAN STOK DAN TRANSAKSI PENJUALAN       " + " " * 17 + "║")
    print("║" + "                         GABAH                         " + " " * 17 + "║")
    print("║" + " " * 72 + "║")
    print("╠" + "═" * 72 + "╣")
    print("║" + "             ✧ SELAMAT DATANG DI SIGAP ✧              " + " " * 17 + "║")
    print("║" + " " * 72 + "║")
    print("╚" + "═" * 72 + "╝")
    print()


def menu_utama():
    tampilkan_header()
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