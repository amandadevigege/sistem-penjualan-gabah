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