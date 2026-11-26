from flask import Blueprint, jsonify, request

from models.user import User
from util.auth import pengguna_saat_ini, role_required
from util.errors import ConflictError, NotFoundError, ValidationError
from util.security import hash_password
from util.validators import teks


class PenggunaController:
    def __init__(self, dao):
        self._dao = dao

    def tampil_semua(self):
        return [u.to_dict() for u in self._dao.get_all()]

    def tambah(self, data):
        password = teks(data, "password", "Password", maks=100)
        if len(password) < 6:
            raise ValidationError("Password minimal 6 karakter.")
        u = User.buat(data.get("role"), None,
                      teks(data, "username", "Username", maks=50),
                      hash_password(password),
                      teks(data, "nama_lengkap", "Nama lengkap", maks=100))
        return self._dao.insert(u).to_dict()

    def ubah(self, id_user, data, pelaku):
        lama = self._dao.get_by_id(id_user)
        if lama is None:
            raise NotFoundError("Pengguna tidak ditemukan.")
        role = data.get("role", lama.get_hak_akses())
        status = data.get("status", lama.status)
        if id_user == pelaku.id_user and (role != "ADMIN" or not int(status)):
            raise ConflictError("Anda tidak dapat menurunkan atau menonaktifkan akun sendiri.")
        password = lama.password
        if data.get("password"):
            if len(data["password"]) < 6:
                raise ValidationError("Password minimal 6 karakter.")
            password = hash_password(data["password"])
        baru = User.buat(role, id_user,
                         teks(data, "username", "Username", maks=50, wajib=False) or lama.username,
                         password,
                         teks(data, "nama_lengkap", "Nama lengkap", maks=100, wajib=False)
                         or lama.nama_lengkap,
                         status)
        return self._dao.update(baru).to_dict()

    def hapus(self, id_user, pelaku):
        if id_user == pelaku.id_user:
            raise ConflictError("Anda tidak dapat menghapus akun sendiri.")
        try:
            self._dao.delete(id_user)
        except ConflictError:
            raise ConflictError("Pengguna sudah punya riwayat transaksi. "
                                "Nonaktifkan akunnya (status 0), jangan dihapus.")


def buat_blueprint(ctrl):
    bp = Blueprint("pengguna", __name__, url_prefix="/api/pengguna")

    @bp.get("")
    @role_required("ADMIN")
    def daftar():
        return jsonify(ctrl.tampil_semua())

    @bp.post("")
    @role_required("ADMIN")
    def tambah():
        return jsonify(ctrl.tambah(request.get_json(silent=True) or {})), 201

    @bp.put("/<int:id_user>")
    @role_required("ADMIN")
    def ubah(id_user):
        return jsonify(ctrl.ubah(id_user, request.get_json(silent=True) or {},
                                 pengguna_saat_ini()))

    @bp.delete("/<int:id_user>")
    @role_required("ADMIN")
    def hapus(id_user):
        ctrl.hapus(id_user, pengguna_saat_ini())
        return jsonify({"pesan": "Pengguna dihapus."})

    return bp
