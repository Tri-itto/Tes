from models.base import Serializable
from util.errors import ValidationError


class Kategori(Serializable):
    def __init__(self, id_kategori, nama_kategori):
        self._id_kategori = id_kategori
        self.nama_kategori = nama_kategori

    @property
    def id_kategori(self):
        return self._id_kategori

    @id_kategori.setter
    def id_kategori(self, nilai):
        self._id_kategori = nilai

    @property
    def nama_kategori(self):
        return self._nama_kategori

    @nama_kategori.setter
    def nama_kategori(self, nilai):
        if not nilai or not str(nilai).strip():
            raise ValidationError("Nama kategori wajib diisi.")
        self._nama_kategori = str(nilai).strip()
