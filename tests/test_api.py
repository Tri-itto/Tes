import os
import unittest

import config
from dao.produk_dao import ProdukDAOImpl
from dao.riwayat_stok_dao import RiwayatStokDAOImpl
from dao.transaksi_dao import TransaksiDAOImpl
from dao.user_dao import UserDAOImpl
from models.transaksi import DetailTransaksi, Pembayaran, Transaksi
from tests.base import DasarTes
from util.errors import ValidationError


class TesLogin(DasarTes):
    def test_login_salah(self):
        r = self.app.test_client().post("/api/login", json={"username": "admin", "password": "x"})
        self.assertEqual(r.status_code, 401)

    def test_belum_login_ditolak(self):
        self.assertEqual(self.app.test_client().get("/api/produk").status_code, 401)

    def test_menu_per_peran(self):
        self.assertIn("pengguna", self.admin.get("/api/me").json["user"]["menu"])
        self.assertEqual(self.kasir.get("/api/me").json["user"]["menu"],
                         ["dashboard", "transaksi", "riwayat"])

    def test_logout(self):
        self.kasir.post("/api/logout")
        self.assertEqual(self.kasir.get("/api/me").status_code, 401)

    def test_akun_nonaktif_tidak_bisa_login(self):
        id_kasir = self.kasir.get("/api/me").json["user"]["id_user"]
        self.admin.put(f"/api/pengguna/{id_kasir}", json={"status": 0})
        self.assertEqual(self.kasir.get("/api/me").status_code, 401)  # sesi langsung tidak berlaku
        r = self.app.test_client().post("/api/login",
                                        json={"username": "kasir1", "password": "kasir123"})
        self.assertEqual(r.status_code, 401)


class TesKategoriProduk(DasarTes):
    def test_kasir_tidak_boleh_ubah_data(self):
        self.assertEqual(self.kasir.post("/api/kategori", json={"nama_kategori": "X"}).status_code, 403)
        self.assertEqual(self.kasir.delete("/api/produk/1").status_code, 403)
        self.assertEqual(self.kasir.get("/api/produk").status_code, 200)  # boleh melihat

    def test_crud_kategori(self):
        r = self.admin.post("/api/kategori", json={"nama_kategori": "Roti"})
        self.assertEqual(r.status_code, 201)
        id_k = r.json["id_kategori"]
        self.assertEqual(self.admin.put(f"/api/kategori/{id_k}", json={"nama_kategori": "Kue"}).json["nama_kategori"], "Kue")
        self.assertEqual(self.admin.post("/api/kategori", json={"nama_kategori": "Kue"}).status_code, 409)
        self.assertEqual(self.admin.delete(f"/api/kategori/{id_k}").status_code, 200)
        self.assertEqual(self.admin.delete("/api/kategori/1").status_code, 409)  # masih dipakai produk

    def test_crud_dan_cari_produk(self):
        data = {"kode_produk": "p100", "nama_produk": "Roti Bakar", "id_kategori": 3,
                "harga": 10000, "stok": 7}
        r = self.admin.post("/api/produk", json=data)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json["kode_produk"], "P100")
        id_p = r.json["id_produk"]
        self.assertEqual(self.admin.post("/api/produk", json=data).status_code, 409)  # kode kembar
        data["harga"] = 12000
        self.assertEqual(self.admin.put(f"/api/produk/{id_p}", json=data).json["harga"], 12000)
        hasil = self.admin.get("/api/produk?cari=roti").json
        self.assertEqual([p["nama_produk"] for p in hasil], ["Roti Bakar"])
        self.assertEqual(len(self.admin.get("/api/produk?cari=P00").json), 6)  # cari lewat kode
        self.assertEqual(self.admin.delete(f"/api/produk/{id_p}").status_code, 200)
        self.assertEqual(self.admin.get(f"/api/produk/{id_p}").status_code, 404)

    def test_validasi_input_produk(self):
        dasar = {"kode_produk": "P9", "nama_produk": "Tes", "id_kategori": 1, "harga": 1000, "stok": 1}
        for kunci, nilai in [("harga", "abc"), ("harga", -5), ("stok", -1), ("harga", 10.5),
                             ("nama_produk", "  "), ("id_kategori", 999)]:
            r = self.admin.post("/api/produk", json={**dasar, kunci: nilai})
            self.assertEqual(r.status_code, 400, (kunci, nilai, r.json))


class TesStok(DasarTes):
    def test_stok_masuk_dan_penyesuaian(self):
        awal = self.stok(1)
        r = self.admin.post("/api/stok", json={"id_produk": 1, "jenis": "MASUK", "jumlah": 10})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(self.stok(1), awal + 10)
        self.admin.post("/api/stok", json={"id_produk": 1, "jenis": "PENYESUAIAN",
                                           "stok_baru": 5, "keterangan": "stok opname"})
        self.assertEqual(self.stok(1), 5)
        riwayat = self.admin.get("/api/stok/riwayat?id_produk=1").json
        self.assertEqual([x["jenis"] for x in riwayat], ["PENYESUAIAN", "MASUK"])
        self.assertEqual((riwayat[0]["stok_sebelum"], riwayat[0]["stok_sesudah"]), (awal + 10, 5))

    def test_stok_validasi_dan_akses(self):
        self.assertEqual(self.admin.post("/api/stok", json={"id_produk": 1, "jenis": "MASUK", "jumlah": 0}).status_code, 400)
        self.assertEqual(self.admin.post("/api/stok", json={"id_produk": 1, "jenis": "KELUAR", "jumlah": 1}).status_code, 400)
        self.assertEqual(self.admin.post("/api/stok", json={"id_produk": 99, "jenis": "MASUK", "jumlah": 1}).status_code, 404)
        self.assertEqual(self.kasir.post("/api/stok", json={"id_produk": 1, "jenis": "MASUK", "jumlah": 1}).status_code, 403)


class TesTransaksi(DasarTes):
    def beli(self, client, items, **kw):
        return client.post("/api/transaksi", json={"items": items, **kw})

    def test_checkout_tunai(self):
        awal = self.stok(1)
        r = self.beli(self.kasir, [{"id_produk": 1, "jumlah": 2}, {"id_produk": 3, "jumlah": 1}],
                      metode="TUNAI", bayar=50000)
        self.assertEqual(r.status_code, 201, r.json)
        t = r.json["transaksi"]
        self.assertEqual((t["total"], t["pembayaran"]["kembalian"]), (34000, 16000))
        self.assertEqual(t["kode_transaksi"], "TRX-00001")
        self.assertEqual(self.stok(1), awal - 2)
        # struk ditulis ke file .txt
        path = os.path.join(config.STRUK_DIR, "struk_TRX-00001.txt")
        self.assertTrue(os.path.exists(path))
        with open(path, encoding="utf-8") as f:
            isi = f.read()
        self.assertIn("Kembalian : Rp 16.000", isi)
        self.assertIn("Nasi Goreng x2", isi)
        # riwayat stok KELUAR tercatat otomatis
        jenis = [x["jenis"] for x in self.admin.get("/api/stok/riwayat?id_produk=1").json]
        self.assertEqual(jenis, ["KELUAR"])

    def test_checkout_qris_dan_transfer(self):
        r = self.beli(self.kasir, [{"id_produk": 2, "jumlah": 1}], metode="QRIS")
        self.assertEqual((r.status_code, r.json["transaksi"]["pembayaran"]["kembalian"]), (201, 0))
        r = self.beli(self.kasir, [{"id_produk": 2, "jumlah": 1}], metode="TRANSFER", bayar=999)
        self.assertEqual(r.json["transaksi"]["pembayaran"]["bayar"], 13000)  # selalu pas total

    def test_gagal_tidak_mengubah_apa_pun(self):
        awal, n = self.stok(1), self.jumlah_transaksi()
        kasus = [
            ([], {"metode": "TUNAI", "bayar": 1}),                                   # kosong
            ([{"id_produk": 1, "jumlah": 2}], {"metode": "TUNAI", "bayar": 1000}),   # uang kurang
            ([{"id_produk": 1, "jumlah": 2}], {"metode": "TUNAI"}),                  # lupa bayar
            ([{"id_produk": 1, "jumlah": 999}], {"metode": "QRIS"}),                 # stok kurang
            ([{"id_produk": 1, "jumlah": 0}], {"metode": "QRIS"}),                   # jumlah nol
            ([{"id_produk": 77, "jumlah": 1}], {"metode": "QRIS"}),                  # produk tak ada
            ([{"id_produk": 1, "jumlah": 1}], {"metode": "KARTU"}),                  # metode salah
        ]
        for items, kw in kasus:
            r = self.beli(self.kasir, items, **kw)
            self.assertEqual(r.status_code, 400, (items, kw, r.json))
        self.assertEqual((self.stok(1), self.jumlah_transaksi()), (awal, n))

    def test_rollback_atomik_di_level_dao(self):
        """Item pertama valid, item kedua melebihi stok: SEMUA harus dibatalkan."""
        produk_dao = ProdukDAOImpl()
        dao = TransaksiDAOImpl(produk_dao, RiwayatStokDAOImpl())
        kasir = UserDAOImpl().get_by_username("kasir1")
        p1, p3 = produk_dao.get_by_id(1), produk_dao.get_by_id(3)
        nakal = DetailTransaksi(p3, p3.stok + 100)    # sengaja melewati validasi keranjang
        t = Transaksi(kasir, Pembayaran(0, "QRIS", 0), [DetailTransaksi(p1, 1), nakal])
        with self.assertRaises(ValidationError):
            dao.insert(t)
        self.assertEqual(self.stok(1), 20)
        self.assertEqual(self.stok(3), 40)
        self.assertEqual(self.jumlah_transaksi(), 0)
        self.assertEqual(self.admin.get("/api/stok/riwayat").json, [])

    def test_riwayat_kasir_hanya_miliknya(self):
        self.beli(self.kasir, [{"id_produk": 3, "jumlah": 1}], metode="QRIS")
        self.beli(self.admin, [{"id_produk": 3, "jumlah": 1}], metode="QRIS")
        self.assertEqual(len(self.kasir.get("/api/transaksi").json), 1)
        self.assertEqual(len(self.admin.get("/api/transaksi").json), 2)
        self.assertEqual(self.kasir.get("/api/transaksi/2").status_code, 403)
        self.assertEqual(self.kasir.get("/api/transaksi/1").status_code, 200)
        self.assertEqual(self.kasir.get("/api/transaksi/99").status_code, 404)

    def test_unduh_struk(self):
        self.beli(self.kasir, [{"id_produk": 3, "jumlah": 2}], metode="TUNAI", bayar=10000)
        r = self.kasir.get("/api/transaksi/1/struk")
        self.assertEqual(r.status_code, 200)
        self.assertIn("text/plain", r.content_type)
        self.assertIn("attachment", r.headers["Content-Disposition"])
        self.assertIn("Kembalian : Rp 2.000", r.get_data(as_text=True))

    def test_laporan_dan_dashboard(self):
        self.beli(self.kasir, [{"id_produk": 1, "jumlah": 1}], metode="TUNAI", bayar=20000)   # 15000
        self.beli(self.kasir, [{"id_produk": 3, "jumlah": 2}], metode="QRIS")                 # 8000
        self.beli(self.admin, [{"id_produk": 4, "jumlah": 1}], metode="QRIS")                 # 8000
        lap = self.admin.get("/api/laporan").json
        self.assertEqual(lap["jumlah_transaksi"], 3)
        self.assertEqual(lap["total_penjualan"], 31000)
        self.assertEqual(lap["per_metode"]["TUNAI"], {"jumlah": 1, "total": 15000})
        self.assertEqual(lap["per_metode"]["QRIS"], {"jumlah": 2, "total": 16000})
        self.assertEqual(lap["per_metode"]["TRANSFER"], {"jumlah": 0, "total": 0})
        self.assertEqual(self.kasir.get("/api/laporan").status_code, 403)
        dash = self.kasir.get("/api/dashboard").json
        self.assertEqual((dash["jumlah_produk"], dash["transaksi_hari_ini"], dash["pendapatan_hari_ini"]),
                         (6, 3, 31000))

    def test_produk_yang_pernah_terjual_tidak_bisa_dihapus(self):
        self.beli(self.kasir, [{"id_produk": 3, "jumlah": 1}], metode="QRIS")
        self.assertEqual(self.admin.delete("/api/produk/3").status_code, 409)


class TesPengguna(DasarTes):
    def test_crud_pengguna(self):
        r = self.admin.post("/api/pengguna", json={"username": "kasir2", "password": "rahasia1",
                                                   "nama_lengkap": "Kasir Dua", "role": "KASIR"})
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("password", r.json)
        id_baru = r.json["id_user"]
        baru = self.app.test_client()
        self.login(baru, "kasir2", "rahasia1")
        self.assertEqual(baru.get("/api/pengguna").status_code, 403)
        self.assertEqual(self.admin.put(f"/api/pengguna/{id_baru}",
                                        json={"nama_lengkap": "Dua Kasir"}).json["nama_lengkap"], "Dua Kasir")
        self.assertEqual(self.admin.delete(f"/api/pengguna/{id_baru}").status_code, 200)

    def test_validasi_pengguna(self):
        dasar = {"username": "u", "password": "rahasia1", "nama_lengkap": "U", "role": "KASIR"}
        self.assertEqual(self.admin.post("/api/pengguna", json={**dasar, "password": "123"}).status_code, 400)
        self.assertEqual(self.admin.post("/api/pengguna", json={**dasar, "role": "BOS"}).status_code, 400)
        self.assertEqual(self.admin.post("/api/pengguna", json={**dasar, "username": "admin"}).status_code, 409)

    def test_admin_tidak_bisa_mengunci_diri_sendiri(self):
        id_admin = self.admin.get("/api/me").json["user"]["id_user"]
        self.assertEqual(self.admin.delete(f"/api/pengguna/{id_admin}").status_code, 409)
        self.assertEqual(self.admin.put(f"/api/pengguna/{id_admin}", json={"status": 0}).status_code, 409)
        self.assertEqual(self.admin.put(f"/api/pengguna/{id_admin}", json={"role": "KASIR"}).status_code, 409)

    def test_pengguna_dengan_transaksi_tidak_dihapus(self):
        self.kasir.post("/api/transaksi", json={"items": [{"id_produk": 3, "jumlah": 1}], "metode": "QRIS"})
        id_kasir = self.kasir.get("/api/me").json["user"]["id_user"]
        r = self.admin.delete(f"/api/pengguna/{id_kasir}")
        self.assertEqual(r.status_code, 409)
        self.assertIn("Nonaktifkan", r.json["error"])

    def test_ganti_password(self):
        id_kasir = self.kasir.get("/api/me").json["user"]["id_user"]
        self.admin.put(f"/api/pengguna/{id_kasir}", json={"password": "baru12345"})
        c = self.app.test_client()
        self.assertEqual(c.post("/api/login", json={"username": "kasir1", "password": "kasir123"}).status_code, 401)
        self.assertEqual(c.post("/api/login", json={"username": "kasir1", "password": "baru12345"}).status_code, 200)


if __name__ == "__main__":
    unittest.main()
