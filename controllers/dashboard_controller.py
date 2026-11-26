from flask import Blueprint, jsonify

from util.auth import login_required


class DashboardController:
    def __init__(self, produk_dao, transaksi_dao):
        self._produk_dao = produk_dao
        self._transaksi_dao = transaksi_dao

    def ringkasan(self):
        data = {"jumlah_produk": self._produk_dao.hitung()}
        data.update(self._transaksi_dao.ringkasan_hari_ini())
        return data


def buat_blueprint(ctrl):
    bp = Blueprint("dashboard", __name__, url_prefix="/api")

    @bp.get("/dashboard")
    @login_required
    def dashboard():
        return jsonify(ctrl.ringkasan())

    return bp
