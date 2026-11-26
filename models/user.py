"""User (abstract) -> Admin dan Kasir.

Menerapkan: encapsulation (atribut private + property), abstraction
(class abstrak), inheritance, dan polymorphism (get_hak_akses / menu_diizinkan).
"""
from abc import ABC, abstractmethod

from models.base import Serializable
from util.errors import ValidationError


class User(Serializable, ABC):
    _disembunyikan = ("password",)

    def __init__(self, id_user, username, password, nama_lengkap, status=1):
        self._id_user = id_user
        self.username = username
        self._password = password
        self.nama_lengkap = nama_lengkap
        self._status = int(status)

    # ---- getter / setter (encapsulation) ----
    @property
    def id_user(self):
        return self._id_user

    @id_user.setter
    def id_user(self, nilai):
        self._id_user = nilai

    @property
    def username(self):
        return self._username

    @username.setter
    def username(self, nilai):
        if not nilai or not str(nilai).strip():
            raise ValidationError("Username wajib diisi.")
        self._username = str(nilai).strip()

    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, nilai):
        self._password = nilai

    @property
    def nama_lengkap(self):
        return self._nama_lengkap

    @nama_lengkap.setter
    def nama_lengkap(self, nilai):
        if not nilai or not str(nilai).strip():
            raise ValidationError("Nama lengkap wajib diisi.")
        self._nama_lengkap = str(nilai).strip()

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, nilai):
        self._status = 1 if int(nilai) else 0

    @property
    def aktif(self):
        return self._status == 1

    @property
    def role(self):
        return self.get_hak_akses()

    # ---- method abstrak: wajib diisi oleh class turunan ----
    @abstractmethod
    def get_hak_akses(self):
        """Mengembalikan nama peran: 'ADMIN' atau 'KASIR'."""

    @abstractmethod
    def menu_diizinkan(self):
        """Mengembalikan daftar menu yang boleh diakses."""

    def to_dict(self):
        data = super().to_dict()
        data["menu"] = self.menu_diizinkan()
        return data

    # ---- factory: membuat Admin / Kasir sesuai peran ----
    @staticmethod
    def buat(role, id_user, username, password, nama_lengkap, status=1):
        kelas = {"ADMIN": Admin, "KASIR": Kasir}.get(role)
        if kelas is None:
            raise ValidationError("Peran harus ADMIN atau KASIR.")
        return kelas(id_user, username, password, nama_lengkap, status)


class Admin(User):
    def get_hak_akses(self):
        return "ADMIN"

    def menu_diizinkan(self):
        return ["dashboard", "produk", "kategori", "stok",
                "transaksi", "riwayat", "laporan", "pengguna"]


class Kasir(User):
    def get_hak_akses(self):
        return "KASIR"

    def menu_diizinkan(self):
        return ["dashboard", "transaksi", "riwayat"]
