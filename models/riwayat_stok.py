from datetime import datetime

from models.base import Serializable

JENIS_VALID = ("MASUK", "KELUAR", "PENYESUAIAN")


class RiwayatStok(Serializable):
    def __init__(self, produk, user, jenis, jumlah, stok_sebelum, stok_sesudah,
                 keterangan=None, tanggal=None, id_riwayat=None):
        self._id_riwayat = id_riwayat
        self._produk = produk
        self._user = user
        self._jenis = jenis
        self._jumlah = jumlah
        self._stok_sebelum = stok_sebelum
        self._stok_sesudah = stok_sesudah
        self._keterangan = keterangan
        self._tanggal = tanggal or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def id_riwayat(self):
        return self._id_riwayat

    @property
    def produk(self):
        return self._produk

    @property
    def user(self):
        return self._user

    @property
    def jenis(self):
        return self._jenis

    @property
    def jumlah(self):
        return self._jumlah

    @property
    def stok_sebelum(self):
        return self._stok_sebelum

    @property
    def stok_sesudah(self):
        return self._stok_sesudah

    @property
    def keterangan(self):
        return self._keterangan

    @property
    def tanggal(self):
        return self._tanggal
