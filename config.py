"""Konfigurasi aplikasi Canteen Camp."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Lokasi file database SQLite (bisa diganti lewat environment variable).
DB_PATH = os.environ.get("CANTEEN_DB", os.path.join(BASE_DIR, "data", "canteen_camp.db"))

# Folder tempat file struk (.txt) disimpan.
STRUK_DIR = os.environ.get("CANTEEN_STRUK", os.path.join(BASE_DIR, "struk"))

# Kunci untuk menandatangani cookie sesi. GANTI di lingkungan sebenarnya.
SECRET_KEY = os.environ.get("CANTEEN_SECRET", "ganti-kunci-rahasia-ini")

SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")
