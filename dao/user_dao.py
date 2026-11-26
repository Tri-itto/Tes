from abc import abstractmethod
from typing import Optional

from dao.base_dao import BaseDAO
from models.user import User
from util.errors import NotFoundError
from util.koneksi_db import KoneksiDB


class UserDAO(BaseDAO[User, int]):
    @abstractmethod
    def get_by_username(self, username) -> Optional[User]:
        """Mencari pengguna berdasarkan username (dipakai saat login)."""

    @abstractmethod
    def hitung_admin_aktif(self) -> int:
        """Jumlah Admin yang statusnya aktif."""


class UserDAOImpl(UserDAO):
    def __init__(self):
        self._db = KoneksiDB.get_instance()

    @staticmethod
    def _ke_objek(row):
        # Factory User.buat() memilih Admin atau Kasir sesuai kolom role.
        return User.buat(row["role"], row["id_user"], row["username"],
                         row["password"], row["nama_lengkap"], row["status"])

    def insert(self, u):
        cur = self._db.execute(
            "INSERT INTO users (username, password, nama_lengkap, role, status) "
            "VALUES (?, ?, ?, ?, ?)",
            (u.username, u.password, u.nama_lengkap, u.get_hak_akses(), u.status))
        u.id_user = cur.lastrowid
        return u

    def update(self, u):
        cur = self._db.execute(
            "UPDATE users SET username = ?, password = ?, nama_lengkap = ?, "
            "role = ?, status = ? WHERE id_user = ?",
            (u.username, u.password, u.nama_lengkap, u.get_hak_akses(), u.status, u.id_user))
        if cur.rowcount == 0:
            raise NotFoundError("Pengguna tidak ditemukan.")
        return u

    def delete(self, id_):
        cur = self._db.execute("DELETE FROM users WHERE id_user = ?", (id_,))
        if cur.rowcount == 0:
            raise NotFoundError("Pengguna tidak ditemukan.")

    def get_by_id(self, id_):
        row = self._db.fetch_one("SELECT * FROM users WHERE id_user = ?", (id_,))
        return self._ke_objek(row) if row else None

    def get_all(self):
        rows = self._db.fetch_all("SELECT * FROM users ORDER BY username")
        return [self._ke_objek(r) for r in rows]

    def get_by_username(self, username):
        row = self._db.fetch_one("SELECT * FROM users WHERE username = ?", (username,))
        return self._ke_objek(row) if row else None

    def hitung_admin_aktif(self):
        row = self._db.fetch_one(
            "SELECT COUNT(*) AS n FROM users WHERE role = 'ADMIN' AND status = 1")
        return row["n"]
