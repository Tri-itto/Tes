from models.base import Serializable
from util.errors import ValidationError


class Produk(Serializable):
    def __init__(self, id_produk, kode_produk, nama_produk, kategori, harga, stok):
        self._id_produk = id_produk
        self.kode_produk = kode_produk
        self.nama_produk = nama_produk
        self._kategori = kategori          # objek Kategori
        self.harga = harga
        self.stok = stok

    @property
    def id_produk(self):
        return self._id_produk

    @id_produk.setter
    def id_produk(self, nilai):
        self._id_produk = nilai

    @property
    def kode_produk(self):
        return self._kode_produk

    @kode_produk.setter
    def kode_produk(self, nilai):
        if not nilai or not str(nilai).strip():
            raise ValidationError("Kode produk wajib diisi.")
        self._kode_produk = str(nilai).strip().upper()

    @property
    def nama_produk(self):
        return self._nama_produk

    @nama_produk.setter
    def nama_produk(self, nilai):
        if not nilai or not str(nilai).strip():
            raise ValidationError("Nama produk wajib diisi.")
        self._nama_produk = str(nilai).strip()

    @property
    def kategori(self):
        return self._kategori

    @kategori.setter
    def kategori(self, nilai):
        self._kategori = nilai

    @property
    def harga(self):
        return self._harga

    @harga.setter
    def harga(self, nilai):
        if nilai < 0:
            raise ValidationError("Harga tidak boleh negatif.")
        self._harga = nilai

    @property
    def stok(self):
        return self._stok

    @stok.setter
    def stok(self, nilai):
        if nilai < 0:
            raise ValidationError("Stok tidak boleh negatif.")
        self._stok = nilai
