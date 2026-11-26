import os
import shutil
import tempfile
import unittest

import config
from util.koneksi_db import KoneksiDB


class DasarTes(unittest.TestCase):
    """Setiap tes memakai database dan folder struk sementara yang bersih."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        config.DB_PATH = os.path.join(self.tmp, "tes.db")
        config.STRUK_DIR = os.path.join(self.tmp, "struk")
        KoneksiDB.reset()
        from app import create_app
        self.app = create_app()
        self.admin = self.app.test_client()
        self.kasir = self.app.test_client()
        self.login(self.admin, "admin", "admin123")
        self.login(self.kasir, "kasir1", "kasir123")

    def tearDown(self):
        KoneksiDB.reset()
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def login(client, username, password):
        r = client.post("/api/login", json={"username": username, "password": password})
        assert r.status_code == 200, r.json
        return r

    def stok(self, id_produk):
        return self.admin.get(f"/api/produk/{id_produk}").json["stok"]

    def jumlah_transaksi(self):
        return len(self.admin.get("/api/transaksi").json)
