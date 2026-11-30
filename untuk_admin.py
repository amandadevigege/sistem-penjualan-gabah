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