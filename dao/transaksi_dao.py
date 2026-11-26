import uuid
from abc import abstractmethod
from datetime import date
from typing import List

from dao.base_dao import BaseDAO
from models.kategori import Kategori
from models.produk import Produk
from models.riwayat_stok import RiwayatStok
from models.transaksi import DetailTransaksi, Pembayaran, Transaksi
from models.user import User
from util.errors import NotFoundError
from util.koneksi_db import KoneksiDB

_SELECT = ("SELECT t.*, u.username, u.nama_lengkap, u.role FROM transaksi t "
           "JOIN users u ON u.id_user = t.id_user")


class TransaksiDAO(BaseDAO[Transaksi, int]):
    @abstractmethod
    def get_by_kasir(self, id_user: int) -> List[Transaksi]:
        """Transaksi yang dilayani satu kasir."""

    @abstractmethod
    def laporan(self) -> dict:
        """Rekap penjualan total dan per metode pembayaran."""

    @abstractmethod
    def ringkasan_hari_ini(self) -> dict:
        """Jumlah transaksi dan pendapatan hari ini."""


class TransaksiDAOImpl(TransaksiDAO):
    def __init__(self, produk_dao, riwayat_dao):
        self._db = KoneksiDB.get_instance()
        self._produk_dao = produk_dao
        self._riwayat_dao = riwayat_dao

    # ---- pemetaan baris -> objek ----
    @staticmethod
    def _ke_objek(row, detail=None):
        kasir = User.buat(row["role"], row["id_user"], row["username"], "", row["nama_lengkap"])
        bayar = Pembayaran(row["total"], row["metode_bayar"], row["bayar"])
        return Transaksi(kasir, bayar, detail, row["id_transaksi"],
                         row["kode_transaksi"], row["tanggal"])

    def _ambil_detail(self, id_transaksi):
        rows = self._db.fetch_all(
            "SELECT d.*, p.kode_produk, p.nama_produk, p.id_kategori, p.stok, k.nama_kategori "
            "FROM detail_transaksi d JOIN produk p ON p.id_produk = d.id_produk "
            "JOIN kategori k ON k.id_kategori = p.id_kategori "
            "WHERE d.id_transaksi = ? ORDER BY d.id_detail", (id_transaksi,))
        hasil = []
        for r in rows:
            produk = Produk(r["id_produk"], r["kode_produk"], r["nama_produk"],
                            Kategori(r["id_kategori"], r["nama_kategori"]), r["harga_satuan"], r["stok"])
            hasil.append(DetailTransaksi(produk, r["jumlah"], r["harga_satuan"], r["id_detail"]))
        return hasil

    # ---- simpan transaksi: ATOMIK (commit / rollback) ----
    def insert(self, t):
        with self._db.transaction():
            cur = self._db.execute(
                "INSERT INTO transaksi (kode_transaksi, tanggal, id_user, total, "
                "metode_bayar, bayar, kembalian) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("TMP-" + uuid.uuid4().hex, t.tanggal, t.kasir.id_user, t.total,
                 t.pembayaran.metode, t.pembayaran.bayar, t.pembayaran.kembalian))
            t.id_transaksi = cur.lastrowid
            t.kode_transaksi = f"TRX-{t.id_transaksi:05d}"
            self._db.execute("UPDATE transaksi SET kode_transaksi = ? WHERE id_transaksi = ?",
                             (t.kode_transaksi, t.id_transaksi))

            for d in t.daftar_detail:
                self._db.execute(
                    "INSERT INTO detail_transaksi (id_transaksi, id_produk, harga_satuan, "
                    "jumlah, subtotal) VALUES (?, ?, ?, ?, ?)",
                    (t.id_transaksi, d.produk.id_produk, d.harga_satuan, d.jumlah,
                     d.hitung_subtotal()))
                sebelum = self._produk_dao.get_by_id(d.produk.id_produk)
                if sebelum is None:
                    raise NotFoundError("Produk tidak ditemukan.")
                # gagal (stok tidak cukup) -> exception -> seluruh transaksi di-rollback
                self._produk_dao.ubah_stok(d.produk.id_produk, -d.jumlah)
                self._riwayat_dao.insert(RiwayatStok(
                    sebelum, t.kasir, "KELUAR", d.jumlah, sebelum.stok,
                    sebelum.stok - d.jumlah, f"Penjualan {t.kode_transaksi}", t.tanggal))
        return t

    def update(self, obj):
        raise NotImplementedError("Transaksi yang sudah tersimpan tidak boleh diubah.")

    def delete(self, id_):
        raise NotImplementedError("Transaksi yang sudah tersimpan tidak boleh dihapus.")

    def get_by_id(self, id_):
        row = self._db.fetch_one(_SELECT + " WHERE t.id_transaksi = ?", (id_,))
        return self._ke_objek(row, self._ambil_detail(id_)) if row else None

    def get_all(self):
        rows = self._db.fetch_all(_SELECT + " ORDER BY t.id_transaksi DESC")
        return [self._ke_objek(r) for r in rows]

    def get_by_kasir(self, id_user):
        rows = self._db.fetch_all(_SELECT + " WHERE t.id_user = ? ORDER BY t.id_transaksi DESC",
                                  (id_user,))
        return [self._ke_objek(r) for r in rows]

    def laporan(self):
        rows = self._db.fetch_all(
            "SELECT metode_bayar, COUNT(*) AS jumlah, COALESCE(SUM(total), 0) AS total "
            "FROM transaksi GROUP BY metode_bayar")
        per_metode = {m: {"jumlah": 0, "total": 0} for m in ("TUNAI", "QRIS", "TRANSFER")}
        for r in rows:
            per_metode[r["metode_bayar"]] = {"jumlah": r["jumlah"], "total": r["total"]}
        return {
            "jumlah_transaksi": sum(v["jumlah"] for v in per_metode.values()),
            "total_penjualan": sum(v["total"] for v in per_metode.values()),
            "per_metode": per_metode,
        }

    def ringkasan_hari_ini(self):
        row = self._db.fetch_one(
            "SELECT COUNT(*) AS jumlah, COALESCE(SUM(total), 0) AS total "
            "FROM transaksi WHERE substr(tanggal, 1, 10) = ?", (date.today().isoformat(),))
        return {"transaksi_hari_ini": row["jumlah"], "pendapatan_hari_ini": row["total"]}
