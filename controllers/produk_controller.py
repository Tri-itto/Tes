from flask import Blueprint, jsonify, request

from models.kategori import Kategori
from models.produk import Produk
from util.auth import login_required, role_required
from util.errors import NotFoundError, ValidationError
from util.validators import angka_bulat, teks


class ProdukController:
    def __init__(self, dao, kategori_dao):
        self._dao = dao
        self._kategori_dao = kategori_dao

    def tampil_semua(self, kata=None):
        daftar = self._dao.cari(kata) if kata and kata.strip() else self._dao.get_all()
        return [p.to_dict() for p in daftar]

    def detail(self, id_produk):
        p = self._dao.get_by_id(id_produk)
        if p is None:
            raise NotFoundError("Produk tidak ditemukan.")
        return p

    def _bangun(self, data, id_produk=None):
        id_kategori = angka_bulat(data, "id_kategori", "Kategori", minimum=1)
        kategori = self._kategori_dao.get_by_id(id_kategori)
        if kategori is None:
            raise ValidationError("Kategori tidak ditemukan.")
        return Produk(id_produk,
                      teks(data, "kode_produk", "Kode produk", maks=20),
                      teks(data, "nama_produk", "Nama produk", maks=100),
                      kategori,
                      angka_bulat(data, "harga", "Harga", minimum=0),
                      angka_bulat(data, "stok", "Stok", minimum=0))

    def tambah(self, data):
        return self._dao.insert(self._bangun(data)).to_dict()

    def ubah(self, id_produk, data):
        self.detail(id_produk)  # pastikan ada
        return self._dao.update(self._bangun(data, id_produk)).to_dict()

    def hapus(self, id_produk):
        self._dao.delete(id_produk)


def buat_blueprint(ctrl):
    bp = Blueprint("produk", __name__, url_prefix="/api/produk")

    @bp.get("")
    @login_required
    def daftar():
        return jsonify(ctrl.tampil_semua(request.args.get("cari")))

    @bp.get("/<int:id_produk>")
    @login_required
    def detail(id_produk):
        return jsonify(ctrl.detail(id_produk).to_dict())

    @bp.post("")
    @role_required("ADMIN")
    def tambah():
        return jsonify(ctrl.tambah(request.get_json(silent=True) or {})), 201

    @bp.put("/<int:id_produk>")
    @role_required("ADMIN")
    def ubah(id_produk):
        return jsonify(ctrl.ubah(id_produk, request.get_json(silent=True) or {}))

    @bp.delete("/<int:id_produk>")
    @role_required("ADMIN")
    def hapus(id_produk):
        ctrl.hapus(id_produk)
        return jsonify({"pesan": "Produk dihapus."})

    return bp
