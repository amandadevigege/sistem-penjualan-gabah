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