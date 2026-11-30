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