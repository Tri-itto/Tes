-- Skema database Canteen Camp (sesuai ERD).
-- Nilai uang disimpan sebagai bilangan bulat rupiah.

CREATE TABLE IF NOT EXISTS users (
    id_user      INTEGER PRIMARY KEY AUTOINCREMENT,
    username     TEXT    NOT NULL UNIQUE,
    password     TEXT    NOT NULL,
    nama_lengkap TEXT    NOT NULL,
    role         TEXT    NOT NULL CHECK (role IN ('ADMIN', 'KASIR')),
    status       INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS kategori (
    id_kategori   INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_kategori TEXT    NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS produk (
    id_produk   INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_produk TEXT    NOT NULL UNIQUE,
    nama_produk TEXT    NOT NULL,
    id_kategori INTEGER NOT NULL REFERENCES kategori (id_kategori),
    harga       INTEGER NOT NULL CHECK (harga >= 0),
    stok        INTEGER NOT NULL DEFAULT 0 CHECK (stok >= 0)
);

CREATE TABLE IF NOT EXISTS transaksi (
    id_transaksi   INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_transaksi TEXT    NOT NULL UNIQUE,
    tanggal        TEXT    NOT NULL,
    id_user        INTEGER NOT NULL REFERENCES users (id_user),
    total          INTEGER NOT NULL,
    metode_bayar   TEXT    NOT NULL CHECK (metode_bayar IN ('TUNAI', 'QRIS', 'TRANSFER')),
    bayar          INTEGER NOT NULL,
    kembalian      INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS detail_transaksi (
    id_detail    INTEGER PRIMARY KEY AUTOINCREMENT,
    id_transaksi INTEGER NOT NULL REFERENCES transaksi (id_transaksi),
    id_produk    INTEGER NOT NULL REFERENCES produk (id_produk),
    harga_satuan INTEGER NOT NULL,
    jumlah       INTEGER NOT NULL CHECK (jumlah > 0),
    subtotal     INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS riwayat_stok (
    id_riwayat   INTEGER PRIMARY KEY AUTOINCREMENT,
    id_produk    INTEGER NOT NULL REFERENCES produk (id_produk),
    id_user      INTEGER NOT NULL REFERENCES users (id_user),
    jenis        TEXT    NOT NULL CHECK (jenis IN ('MASUK', 'KELUAR', 'PENYESUAIAN')),
    jumlah       INTEGER NOT NULL,
    stok_sebelum INTEGER NOT NULL,
    stok_sesudah INTEGER NOT NULL,
    keterangan   TEXT,
    tanggal      TEXT    NOT NULL
);
