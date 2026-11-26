"""Titik masuk aplikasi Canteen Camp (backend Flask).

Alur: HTML (View) -> routes/Controller -> DAO -> KoneksiDB (Singleton) -> database.
"""
import logging
import os

from flask import Flask, g, jsonify, send_from_directory, session

import config
from controllers import (auth_controller, dashboard_controller, kategori_controller,
                         pengguna_controller, produk_controller, stok_controller,
                         transaksi_controller)
from dao.kategori_dao import KategoriDAOImpl
from dao.produk_dao import ProdukDAOImpl
from dao.riwayat_stok_dao import RiwayatStokDAOImpl
from dao.transaksi_dao import TransaksiDAOImpl
from dao.user_dao import UserDAOImpl
from database.seed import seed_jika_kosong
from util.errors import AppError
from util.koneksi_db import KoneksiDB

FRONTEND_DIR = os.path.join(config.BASE_DIR, "frontend")


def create_app():
    app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
    app.config.update(SECRET_KEY=config.SECRET_KEY, SESSION_COOKIE_HTTPONLY=True,
                      SESSION_COOKIE_SAMESITE="Lax", JSON_SORT_KEYS=False)

    db = KoneksiDB.get_instance()
    db.init_schema()
    seed_jika_kosong()

    # ---- DAO (akses database) ----
    user_dao = UserDAOImpl()
    kategori_dao = KategoriDAOImpl()
    produk_dao = ProdukDAOImpl()
    riwayat_dao = RiwayatStokDAOImpl()
    transaksi_dao = TransaksiDAOImpl(produk_dao, riwayat_dao)

    # ---- Controller + route ----
    app.register_blueprint(auth_controller.buat_blueprint(auth_controller.AuthController(user_dao)))
    app.register_blueprint(kategori_controller.buat_blueprint(
        kategori_controller.KategoriController(kategori_dao)))
    app.register_blueprint(produk_controller.buat_blueprint(
        produk_controller.ProdukController(produk_dao, kategori_dao)))
    app.register_blueprint(stok_controller.buat_blueprint(
        stok_controller.StokController(produk_dao, riwayat_dao)))
    app.register_blueprint(transaksi_controller.buat_blueprint(
        transaksi_controller.TransaksiController(produk_dao, transaksi_dao)))
    app.register_blueprint(pengguna_controller.buat_blueprint(
        pengguna_controller.PenggunaController(user_dao)))
    app.register_blueprint(dashboard_controller.buat_blueprint(
        dashboard_controller.DashboardController(produk_dao, transaksi_dao)))

    @app.before_request
    def muat_pengguna():
        g.user = None
        id_user = session.get("user_id")
        if id_user is not None:
            user = user_dao.get_by_id(id_user)
            if user is None or not user.aktif:
                session.clear()
            else:
                g.user = user

    @app.get("/")
    def beranda():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    # ---- penanganan error -> JSON ----
    @app.errorhandler(AppError)
    def tangani_app_error(e):
        return jsonify({"error": e.pesan}), e.status_code

    @app.errorhandler(404)
    def tidak_ditemukan(_):
        return jsonify({"error": "Alamat tidak ditemukan."}), 404

    @app.errorhandler(405)
    def metode_salah(_):
        return jsonify({"error": "Metode HTTP tidak diizinkan."}), 405

    @app.errorhandler(Exception)
    def tangani_umum(e):
        logging.exception("Kesalahan tak terduga")
        return jsonify({"error": "Terjadi kesalahan pada server."}), 500

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
