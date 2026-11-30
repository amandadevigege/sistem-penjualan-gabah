-- Tabel akun admin dan pembeli
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL
);

SELECT id, nama, username, role
FROM users;

-- Tabel data gabah
CREATE TABLE gabah (
    id SERIAL PRIMARY KEY,
    varietas VARCHAR(100) NOT NULL,
    harga_per_kg BIGINT NOT NULL,
    stok INTEGER NOT NULL
);

SELECT * FROM gabah;

-- Tabel pesanan
CREATE TABLE pesanan (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    gabah_id INTEGER REFERENCES gabah(id),
    tanggal_pesanan TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    varietas VARCHAR(100) NOT NULL,
    harga_per_kg BIGINT NOT NULL,
    jumlah_pesanan INTEGER NOT NULL,
    total_harga BIGINT NOT NULL,
    status_pesanan VARCHAR(30) DEFAULT 'Menunggu Diproses',
    metode_pembayaran VARCHAR(20) DEFAULT 'COD',
    status_pembayaran VARCHAR(20) DEFAULT 'Belum Dibayar'
);

SELECT * FROM pesanan;