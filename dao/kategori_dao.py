from abc import abstractmethod
from typing import Optional

from dao.base_dao import BaseDAO
from models.kategori import Kategori
from util.errors import NotFoundError
from util.koneksi_db import KoneksiDB


class KategoriDAO(BaseDAO[Kategori, int]):
    """Interface DAO kategori (belum ada method tambahan)."""


class KategoriDAOImpl(KategoriDAO):
    def __init__(self):
        self._db = KoneksiDB.get_instance()

    @staticmethod
    def _ke_objek(row):
        return Kategori(row["id_kategori"], row["nama_kategori"])

    def insert(self, k):
        cur = self._db.execute("INSERT INTO kategori (nama_kategori) VALUES (?)",
                               (k.nama_kategori,))
        k.id_kategori = cur.lastrowid
        return k

    def update(self, k):
        cur = self._db.execute("UPDATE kategori SET nama_kategori = ? WHERE id_kategori = ?",
                               (k.nama_kategori, k.id_kategori))
        if cur.rowcount == 0:
            raise NotFoundError("Kategori tidak ditemukan.")
        return k

    def delete(self, id_):
        cur = self._db.execute("DELETE FROM kategori WHERE id_kategori = ?", (id_,))
        if cur.rowcount == 0:
            raise NotFoundError("Kategori tidak ditemukan.")

    def get_by_id(self, id_) -> Optional[Kategori]:
        row = self._db.fetch_one("SELECT * FROM kategori WHERE id_kategori = ?", (id_,))
        return self._ke_objek(row) if row else None

    def get_all(self):
        rows = self._db.fetch_all("SELECT * FROM kategori ORDER BY nama_kategori")
        return [self._ke_objek(r) for r in rows]
