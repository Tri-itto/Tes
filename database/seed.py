"""Data awal: akun Admin/Kasir dan contoh kategori + produk."""
from util.koneksi_db import KoneksiDB
from util.security import hash_password


def seed_jika_kosong():
    db = KoneksiDB.get_instance()
    if db.fetch_one("SELECT 1 FROM users LIMIT 1"):
        return False
    with db.transaction():
        for username, pw, nama, role in [
            ("admin", "admin123", "Administrator", "ADMIN"),
            ("kasir1", "kasir123", "Kasir Satu", "KASIR"),
        ]:
            db.execute("INSERT INTO users (username, password, nama_lengkap, role, status) "
                       "VALUES (?, ?, ?, ?, 1)", (username, hash_password(pw), nama, role))
        for nama in ("Makanan", "Minuman", "Snack"):
            db.execute("INSERT INTO kategori (nama_kategori) VALUES (?)", (nama,))
        contoh = [("P001", "Nasi Goreng", 1, 15000, 20), ("P002", "Mie Ayam", 1, 13000, 15),
                  ("P003", "Es Teh", 2, 4000, 40), ("P004", "Kopi Susu", 2, 8000, 25),
                  ("P005", "Keripik", 3, 5000, 30), ("P006", "Air Mineral", 2, 3000, 50)]
        for kode, nama, kat, harga, stok in contoh:
            db.execute("INSERT INTO produk (kode_produk, nama_produk, id_kategori, harga, stok) "
                       "VALUES (?, ?, ?, ?, ?)", (kode, nama, kat, harga, stok))
    return True
