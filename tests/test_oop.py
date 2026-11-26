import unittest

from dao.base_dao import BaseDAO
from dao.produk_dao import ProdukDAO, ProdukDAOImpl
from models.kategori import Kategori
from models.produk import Produk
from models.transaksi import Keranjang, Pembayaran
from models.user import Admin, Kasir, User
from tests.base import DasarTes
from util.errors import ValidationError
from util.koneksi_db import KoneksiDB


class TesOOP(unittest.TestCase):
    def test_user_abstrak_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            User(1, "a", "b", "c")

    def test_polymorphism_hak_akses(self):
        a = User.buat("ADMIN", 1, "admin", "x", "Admin")
        k = User.buat("KASIR", 2, "kasir", "x", "Kasir")
        self.assertIsInstance(a, Admin)
        self.assertIsInstance(k, Kasir)
        self.assertEqual((a.get_hak_akses(), k.get_hak_akses()), ("ADMIN", "KASIR"))
        self.assertIn("pengguna", a.menu_diizinkan())
        self.assertNotIn("produk", k.menu_diizinkan())

    def test_encapsulation_validasi_setter(self):
        p = Produk(1, "p1", "Es Teh", Kategori(1, "Minuman"), 4000, 5)
        with self.assertRaises(ValidationError):
            p.harga = -1
        with self.assertRaises(ValidationError):
            p.stok = -5
        self.assertEqual(p.kode_produk, "P1")

    def test_password_tidak_ikut_json(self):
        self.assertNotIn("password", User.buat("ADMIN", 1, "a", "rahasia", "A").to_dict())

    def test_interface_dao_generic(self):
        self.assertTrue(issubclass(ProdukDAO, BaseDAO))
        with self.assertRaises(TypeError):
            ProdukDAO()

    def test_keranjang_dan_pembayaran(self):
        p = Produk(1, "p1", "Nasi", Kategori(1, "Makanan"), 15000, 5)
        kr = Keranjang()
        kr.tambah_item(p, 2)
        kr.tambah_item(p, 1)          # item sama digabung
        self.assertEqual(len(kr.items), 1)
        self.assertEqual(kr.hitung_total(), 45000)
        with self.assertRaises(ValidationError):
            kr.tambah_item(p, 3)      # total 6 > stok 5
        tunai = Pembayaran(45000)
        tunai.proses("TUNAI", 50000)
        self.assertEqual(tunai.kembalian, 5000)
        with self.assertRaises(ValidationError):
            Pembayaran(45000).proses("TUNAI", 10000)
        qris = Pembayaran(45000)
        qris.proses("QRIS")
        self.assertEqual((qris.bayar, qris.kembalian), (45000, 0))
        with self.assertRaises(ValidationError):
            Pembayaran(1000).proses("KARTU", 1000)


class TesSingleton(DasarTes):
    def test_satu_instance(self):
        self.assertIs(KoneksiDB(), KoneksiDB.get_instance())
        self.assertIs(ProdukDAOImpl()._db, KoneksiDB())


if __name__ == "__main__":
    unittest.main()
