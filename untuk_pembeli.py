from database import get_connection
from keamanan_akun import verify_password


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