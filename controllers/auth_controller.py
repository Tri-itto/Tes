from flask import Blueprint, jsonify, request, session

from util.auth import login_required, pengguna_saat_ini
from util.errors import AuthError
from util.security import verifikasi_password
from util.validators import teks


class AuthController:
    def __init__(self, user_dao):
        self._dao = user_dao

    def login(self, data):
        username = teks(data, "username", "Username")
        password = teks(data, "password", "Password", maks=200)
        user = self._dao.get_by_username(username)
        if user is None or not verifikasi_password(password, user.password):
            raise AuthError("Username atau password salah.")
        if not user.aktif:
            raise AuthError("Akun dinonaktifkan. Hubungi Admin.")
        return user


def buat_blueprint(ctrl):
    bp = Blueprint("auth", __name__, url_prefix="/api")

    @bp.post("/login")
    def login():
        user = ctrl.login(request.get_json(silent=True) or {})
        session.clear()
        session["user_id"] = user.id_user
        return jsonify({"user": user.to_dict()})

    @bp.post("/logout")
    def logout():
        session.clear()
        return jsonify({"pesan": "Berhasil logout."})

    @bp.get("/me")
    @login_required
    def me():
        return jsonify({"user": pengguna_saat_ini().to_dict()})

    return bp
