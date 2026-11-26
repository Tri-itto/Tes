from abc import abstractmethod
from typing import List

from dao.base_dao import BaseDAO
from models.kategori import Kategori
from models.produk import Produk
from models.riwayat_stok import RiwayatStok
from models.user import User
from util.koneksi_db import KoneksiDB

_SELECT = ("SELECT r.*, p.kode_produk, p.nama_produk, p.id_kategori, p.harga, p.stok, "
           "k.nama_kategori, u.username, u.nama_lengkap, u.role "
           "FROM riwayat_stok r "
           "JOIN produk p ON p.id_produk = r.id_produk "
           "JOIN kategori k ON k.id_kategori = p.id_kategori "
           "JOIN users u ON u.id_user = r.id_user")


class RiwayatStokDAO(BaseDAO[RiwayatStok, int]):
    @abstractmethod
    def get_by_produk(self, id_produk: int) -> List[RiwayatStok]:
        """Riwayat stok satu produk."""


class RiwayatStokDAOImpl(RiwayatStokDAO):
    """Riwayat stok bersifat catatan permanen: tidak boleh diubah atau dihapus."""

    def __init__(self):
        self._db = KoneksiDB.get_instance()

    @staticmethod
    def _ke_objek(row):
        produk = Produk(row["id_produk"], row["kode_produk"], row["nama_produk"],
                        Kategori(row["id_kategori"], row["nama_kategori"]), row["harga"], row["stok"])
        user = User.buat(row["role"], row["id_user"], row["username"], "", row["nama_lengkap"])
        return RiwayatStok(produk, user, row["jenis"], row["jumlah"], row["stok_sebelum"],
                           row["stok_sesudah"], row["keterangan"], row["tanggal"],
                           row["id_riwayat"])

    def insert(self, r):
        self._db.execute(
            "INSERT INTO riwayat_stok (id_produk, id_user, jenis, jumlah, stok_sebelum, "
            "stok_sesudah, keterangan, tanggal) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (r.produk.id_produk, r.user.id_user, r.jenis, r.jumlah, r.stok_sebelum,
             r.stok_sesudah, r.keterangan, r.tanggal))
        return r

    def update(self, obj):
        raise NotImplementedError("Riwayat stok tidak boleh diubah.")

    def delete(self, id_):
        raise NotImplementedError("Riwayat stok tidak boleh dihapus.")

    def get_by_id(self, id_):
        row = self._db.fetch_one(_SELECT + " WHERE r.id_riwayat = ?", (id_,))
        return self._ke_objek(row) if row else None

    def get_all(self):
        rows = self._db.fetch_all(_SELECT + " ORDER BY r.id_riwayat DESC")
        return [self._ke_objek(r) for r in rows]

    def get_by_produk(self, id_produk):
        rows = self._db.fetch_all(_SELECT + " WHERE r.id_produk = ? ORDER BY r.id_riwayat DESC",
                                  (id_produk,))
        return [self._ke_objek(r) for r in rows]
