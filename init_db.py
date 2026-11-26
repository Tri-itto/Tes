"""Membuat tabel dan mengisi data awal. Jalankan: python init_db.py"""
from database.seed import seed_jika_kosong
from util.koneksi_db import KoneksiDB

if __name__ == "__main__":
    db = KoneksiDB.get_instance()
    db.init_schema()
    if seed_jika_kosong():
        print("Database dibuat dan data awal diisi.")
        print("Akun awal -> admin / admin123  dan  kasir1 / kasir123 (segera ganti password)")
    else:
        print("Database sudah berisi data, tidak ada yang diubah.")
