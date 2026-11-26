from flask import Blueprint, jsonify, request

from models.kategori import Kategori
from util.auth import login_required, role_required
from util.errors import NotFoundError
from util.validators import teks


class KategoriController:
    def __init__(self, dao):
        self._dao = dao

    def tampil_semua(self):
        return [k.to_dict() for k in self._dao.get_all()]

    def tambah(self, data):
        k = Kategori(None, teks(data, "nama_kategori", "Nama kategori", maks=50))
        return self._dao.insert(k).to_dict()

    def ubah(self, id_kategori, data):
        k = self._dao.get_by_id(id_kategori)
        if k is None:
            raise NotFoundError("Kategori tidak ditemukan.")
        k.nama_kategori = teks(data, "nama_kategori", "Nama kategori", maks=50)
        return self._dao.update(k).to_dict()

    def hapus(self, id_kategori):
        self._dao.delete(id_kategori)


def buat_blueprint(ctrl):
    bp = Blueprint("kategori", __name__, url_prefix="/api/kategori")

    @bp.get("")
    @login_required
    def daftar():
        return jsonify(ctrl.tampil_semua())

    @bp.post("")
    @role_required("ADMIN")
    def tambah():
        return jsonify(ctrl.tambah(request.get_json(silent=True) or {})), 201

    @bp.put("/<int:id_kategori>")
    @role_required("ADMIN")
    def ubah(id_kategori):
        return jsonify(ctrl.ubah(id_kategori, request.get_json(silent=True) or {}))

    @bp.delete("/<int:id_kategori>")
    @role_required("ADMIN")
    def hapus(id_kategori):
        ctrl.hapus(id_kategori)
        return jsonify({"pesan": "Kategori dihapus."})

    return bp
