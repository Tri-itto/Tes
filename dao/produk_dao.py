from abc import abstractmethod
from typing import List, Optional

from dao.base_dao import BaseDAO
from models.kategori import Kategori
from models.produk import Produk
from util.errors import NotFoundError, ValidationError
from util.koneksi_db import KoneksiDB

_SELECT = ("SELECT p.*, k.nama_kategori FROM produk p "
           "JOIN kategori k ON k.id_kategori = p.id_kategori")


class ProdukDAO(BaseDAO[Produk, int]):
    @abstractmethod
    def cari(self, kata: str) -> List[Produk]:
        """Mencari produk berdasarkan nama atau kode."""

    @abstractmethod
    def ubah_stok(self, id_produk: int, selisih: int) -> None:
        """Menambah/mengurangi stok. Gagal bila stok akan menjadi negatif."""

    @abstractmethod
    def hitung(self) -> int:
        """Jumlah produk."""


class ProdukDAOImpl(ProdukDAO):
    def __init__(self):
        self._db = KoneksiDB.get_instance()

    @staticmethod
    def _ke_objek(row):
        kategori = Kategori(row["id_kategori"], row["nama_kategori"])
        return Produk(row["id_produk"], row["kode_produk"], row["nama_produk"],
                      kategori, row["harga"], row["stok"])

    def insert(self, p):
        cur = self._db.execute(
            "INSERT INTO produk (kode_produk, nama_produk, id_kategori, harga, stok) "
            "VALUES (?, ?, ?, ?, ?)",
            (p.kode_produk, p.nama_produk, p.kategori.id_kategori, p.harga, p.stok))
        p.id_produk = cur.lastrowid
        return p

    def update(self, p):
        cur = self._db.execute(
            "UPDATE produk SET kode_produk = ?, nama_produk = ?, id_kategori = ?, "
            "harga = ?, stok = ? WHERE id_produk = ?",
            (p.kode_produk, p.nama_produk, p.kategori.id_kategori, p.harga, p.stok, p.id_produk))
        if cur.rowcount == 0:
            raise NotFoundError("Produk tidak ditemukan.")
        return p

    def delete(self, id_):
        cur = self._db.execute("DELETE FROM produk WHERE id_produk = ?", (id_,))
        if cur.rowcount == 0:
            raise NotFoundError("Produk tidak ditemukan.")

    def get_by_id(self, id_) -> Optional[Produk]:
        row = self._db.fetch_one(_SELECT + " WHERE p.id_produk = ?", (id_,))
        return self._ke_objek(row) if row else None

    def get_all(self):
        rows = self._db.fetch_all(_SELECT + " ORDER BY p.nama_produk")
        return [self._ke_objek(r) for r in rows]

    def cari(self, kata):
        pola = f"%{kata.strip()}%"
        rows = self._db.fetch_all(
            _SELECT + " WHERE p.nama_produk LIKE ? OR p.kode_produk LIKE ? "
                      "ORDER BY p.nama_produk", (pola, pola))
        return [self._ke_objek(r) for r in rows]

    def ubah_stok(self, id_produk, selisih):
        # Syarat 'stok + selisih >= 0' dicek langsung di SQL agar aman dari balapan data.
        cur = self._db.execute(
            "UPDATE produk SET stok = stok + ? WHERE id_produk = ? AND stok + ? >= 0",
            (selisih, id_produk, selisih))
        if cur.rowcount == 0:
            ada = self._db.fetch_one("SELECT 1 FROM produk WHERE id_produk = ?", (id_produk,))
            if not ada:
                raise NotFoundError("Produk tidak ditemukan.")
            raise ValidationError("Stok tidak cukup.")

    def hitung(self):
        return self._db.fetch_one("SELECT COUNT(*) AS n FROM produk")["n"]
