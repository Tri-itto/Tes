from flask import Blueprint, jsonify, request

from models.riwayat_stok import RiwayatStok
from util.auth import pengguna_saat_ini, role_required
from util.errors import NotFoundError, ValidationError
from util.koneksi_db import KoneksiDB
from util.validators import angka_bulat, teks


class StokController:
    def __init__(self, produk_dao, riwayat_dao):
        self._produk_dao = produk_dao
        self._riwayat_dao = riwayat_dao
        self._db = KoneksiDB.get_instance()

    def ubah_stok(self, data, user):
        """jenis MASUK: tambah stok sebanyak 'jumlah'.
        jenis PENYESUAIAN: ubah stok menjadi 'stok_baru' (stok opname)."""
        id_produk = angka_bulat(data, "id_produk", "Produk", minimum=1)
        jenis = data.get("jenis")
        keterangan = teks(data, "keterangan", "Keterangan", maks=200, wajib=False)

        with self._db.transaction():  # stok dan riwayat tersimpan bersama atau batal bersama
            produk = self._produk_dao.get_by_id(id_produk)
            if produk is None:
                raise NotFoundError("Produk tidak ditemukan.")
            if jenis == "MASUK":
                jumlah = angka_bulat(data, "jumlah", "Jumlah", minimum=1)
                selisih = jumlah
            elif jenis == "PENYESUAIAN":
                stok_baru = angka_bulat(data, "stok_baru", "Stok baru", minimum=0)
                selisih = stok_baru - produk.stok
                jumlah = abs(selisih)
            else:
                raise ValidationError("Jenis harus MASUK atau PENYESUAIAN.")

            self._produk_dao.ubah_stok(id_produk, selisih)
            self._riwayat_dao.insert(RiwayatStok(
                produk, user, jenis, jumlah, produk.stok, produk.stok + selisih, keterangan))
        return self._produk_dao.get_by_id(id_produk).to_dict()

    def riwayat(self, id_produk=None):
        if id_produk:
            daftar = self._riwayat_dao.get_by_produk(id_produk)
        else:
            daftar = self._riwayat_dao.get_all()
        return [r.to_dict() for r in daftar]


def buat_blueprint(ctrl):
    bp = Blueprint("stok", __name__, url_prefix="/api/stok")

    @bp.post("")
    @role_required("ADMIN")
    def ubah():
        return jsonify(ctrl.ubah_stok(request.get_json(silent=True) or {},
                                      pengguna_saat_ini())), 201

    @bp.get("/riwayat")
    @role_required("ADMIN")
    def riwayat():
        id_produk = request.args.get("id_produk", type=int)
        return jsonify(ctrl.riwayat(id_produk))

    return bp
