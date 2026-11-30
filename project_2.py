import psycopg2
import pandas as pd

def connectDB():
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="basisdataC",
            dbname="sistem_penjualan_gabah"
        )

        cur = conn.cursor()

        return conn, cur

    except Exception as error:
        print("Koneksi database gagal:", error)
        return None, None

conn, cur = connectDB()

if conn is not None:
    print("Berhasil terhubung ke PostgreSQL!")

    cur.close()
    conn.close()
else:
    print("Gagal terhubung ke database")

from database import get_connection
from keamanan_akun import hash_password, verify_password
from validasi_input import input_teks_wajib, input_angka, validasi_pilihan


#====================================
#REGISTRASI PRMBELI
#====================================

def register():
    print("\n=============================")
    print("REGISTRASI PEMBELI")
    print("===============================")

    nama = input("Nama Lengkap : ").strip()
    username = input("username :").strip()
    password = input("password :").strip()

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
        print("keterangan:", error)
    finally:
        cur.close()
        conn.close()

def login_pembeli():
    print("\n==========================")
    print("LOGIN PEMBELI")
    print("=============================")

    username = input("Username: ").strip()
    password = input("Password: ").strip()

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
        print("terjadi kesalahan:", error)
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

    print(f"\nSelamat Datang, {pembeli[1]}!")
    return pembeli

from database import get_connection
from keamanan_akun import hash_password, verify_password
from validasi_input import input_teks_wajib, input_angka, validasi_pilihan

#===================================
#LOGIN ADMIN
#===================================

def login_admin():
    print("\n==========================")
    print("LOGIN ADMIN")
    print("=============================")

    username = input("Username : ")
    password = input("Pasword : ")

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
    