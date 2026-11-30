import psycopg2
import pandas as pd

def connectDB():
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="basisdataC",
            dbname="untuk algo"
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

def registrasi():
    print("\n=====REGISTRASI DULU=====")

    nama = input("Masukkan Nama Lengkap= ")
    username = input("Masukkan username=")
    password = input("Masukkan Password=")

    if not nama or not username or not password:
        print("SEMUA WAJIB DIISI!")
        return

print("\nRegistrasi berhasil!")
print("Silakan login Menggunakan Akun Anda.")


def login_pembeli():
    print("\n===== LOGIN PEMBELI =====")

    username = input("username : ")
    password = input("Password : ")
        
    if username["password"] == password:
                print("\nLogin berhasil!")
                print(f"Selamat datang, {username['nama']}!")
                return

    else:
         print("Password salah!")
         return

print("Username tidak ditemukan!")
            

def login_ADMIN():
    print("\n===== LOGIN ADMIN =====")

    username = input("username : ")
    password = input("Password : ")

    
    if username["password"] == password:
        print("\nLogin Admin berhasil!")
        print(f"Selamat datang, {username['nama']}!")
        return
        
    else:
        print("Password salah!")
        return