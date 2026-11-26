"""Keranjang, Pembayaran, DetailTransaksi, dan Transaksi."""
from datetime import datetime

from models.base import Serializable
from util.errors import ValidationError

METODE_VALID = ("TUNAI", "QRIS", "TRANSFER")


def format_rupiah(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")


class DetailTransaksi(Serializable):
    def __init__(self, produk, jumlah, harga_satuan=None, id_detail=None):
        if jumlah <= 0:
            raise ValidationError("Jumlah harus lebih dari 0.")
        self._id_detail = id_detail
        self._produk = produk
        self._jumlah = jumlah
        self._harga_satuan = produk.harga if harga_satuan is None else harga_satuan

    @property
    def id_detail(self):
        return self._id_detail

    @property
    def produk(self):
        return self._produk

    @property
    def jumlah(self):
        return self._jumlah

    @property
    def harga_satuan(self):
        return self._harga_satuan

    @property
    def subtotal(self):
        return self.hitung_subtotal()

    def hitung_subtotal(self):
        return self._harga_satuan * self._jumlah

    def tambah_jumlah(self, tambahan):
        self._jumlah += tambahan


class Keranjang:
    """Wadah sementara item belanja sebelum dibayar (aggregation)."""

    def __init__(self):
        self._items = []

    @property
    def items(self):
        return list(self._items)

    def tambah_item(self, produk, jumlah):
        if jumlah <= 0:
            raise ValidationError("Jumlah harus lebih dari 0.")
        for d in self._items:
            if d.produk.id_produk == produk.id_produk:
                if d.jumlah + jumlah > produk.stok:
                    raise ValidationError(
                        f"Stok {produk.nama_produk} tidak cukup (sisa {produk.stok}).")
                d.tambah_jumlah(jumlah)
                return
        if jumlah > produk.stok:
            raise ValidationError(
                f"Stok {produk.nama_produk} tidak cukup (sisa {produk.stok}).")
        self._items.append(DetailTransaksi(produk, jumlah))

    def hapus_item(self, id_produk):
        self._items = [d for d in self._items if d.produk.id_produk != id_produk]

    def hitung_total(self):
        return sum(d.hitung_subtotal() for d in self._items)

    def kosongkan(self):
        self._items.clear()

    def is_kosong(self):
        return not self._items


class Pembayaran(Serializable):
    """Value object pembayaran: TUNAI, QRIS, atau TRANSFER."""

    def __init__(self, total, metode="TUNAI", bayar=0):
        self._total = total
        self._metode = metode
        self._bayar = bayar

    @property
    def metode(self):
        return self._metode

    @property
    def total(self):
        return self._total

    @property
    def bayar(self):
        return self._bayar

    @property
    def kembalian(self):
        return self.hitung_kembalian()

    def proses(self, metode, uang_diterima=None):
        if metode not in METODE_VALID:
            raise ValidationError("Metode bayar harus TUNAI, QRIS, atau TRANSFER.")
        self._metode = metode
        if metode == "TUNAI":
            if uang_diterima is None:
                raise ValidationError("Uang bayar wajib diisi untuk pembayaran tunai.")
            self._bayar = uang_diterima
            if not self.is_cukup():
                raise ValidationError(
                    f"Uang bayar kurang {format_rupiah(self._total - uang_diterima)}.")
        else:  # QRIS / TRANSFER: dibayar pas
            self._bayar = self._total

    def is_cukup(self):
        return self._bayar >= self._total

    def hitung_kembalian(self):
        return self._bayar - self._total


class Transaksi(Serializable):
    def __init__(self, kasir, pembayaran, daftar_detail=None,
                 id_transaksi=None, kode_transaksi=None, tanggal=None):
        self._id_transaksi = id_transaksi
        self._kode_transaksi = kode_transaksi
        self._tanggal = tanggal or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._kasir = kasir
        self._pembayaran = pembayaran
        self._daftar_detail = list(daftar_detail or [])

    @classmethod
    def dari_keranjang(cls, keranjang, kasir, pembayaran):
        return cls(kasir, pembayaran, keranjang.items)

    @property
    def id_transaksi(self):
        return self._id_transaksi

    @id_transaksi.setter
    def id_transaksi(self, nilai):
        self._id_transaksi = nilai

    @property
    def kode_transaksi(self):
        return self._kode_transaksi

    @kode_transaksi.setter
    def kode_transaksi(self, nilai):
        self._kode_transaksi = nilai

    @property
    def tanggal(self):
        return self._tanggal

    @property
    def kasir(self):
        return self._kasir

    @property
    def pembayaran(self):
        return self._pembayaran

    @property
    def daftar_detail(self):
        return list(self._daftar_detail)

    @property
    def total(self):
        return self.hitung_total()

    def tambah_detail(self, detail):
        self._daftar_detail.append(detail)

    def hitung_total(self):
        return sum(d.hitung_subtotal() for d in self._daftar_detail)
