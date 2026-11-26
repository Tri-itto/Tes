"""Fungsi keamanan password (hash)."""
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password_polos):
    return generate_password_hash(password_polos)


def verifikasi_password(password_polos, password_hash):
    return check_password_hash(password_hash, password_polos)
