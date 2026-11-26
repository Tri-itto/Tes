import logging

from flask import Blueprint, Response, jsonify, request

import config
from models.transaksi import Keranjang, Pembayaran, Transaksi
from util.auth import login_required, pengguna_saat_ini, role_required
from util.errors import ForbiddenError, NotFoundError, ValidationError
from util.struk_writer import StrukWriter
from util.validators import angka_bulat, ke_bulat

log = logging.getLogger(__name__)


class TransaksiController:
    def __init__(self, produk_dao, transaksi_dao, struk_writer=None):
        self._produk_dao = produk_dao
        self._dao = transaksi_dao
        self._struk = struk_writer or StrukWriter()

    # ---- keranjang -> pembayaran -> simpan -> struk ----
    def checkout(self, data, kasir):
        items = data.get("items")
        if not isinstance(items, list) or not items:
            raise ValidationError("Keranjang masih kosong.")

        keranjang = Keranjang()
        for item in items:
            if not isinstance(item, dict):
                raise ValidationError("Format item keranjang tidak valid.")
            id_produk = ke_bulat(item.get("id_produk"), "Produk", minimum=1)
            jumlah = ke_bulat(item.get("jumlah"), "Jumlah", minimum=1)
            produk = self._produk_dao.get_by_id(id_produk)
            if produk is None:
                raise ValidationError(f"Produk dengan id {id_produk} tidak ditemukan.")
            keranjang.tambah_item(produk, jumlah)

        pembayaran = Pembayaran(keranjang.hitung_total())
        bayar = angka_bulat(data, "bayar", "Uang bayar", minimum=0, wajib=False)
        pembayaran.proses(data.get("metode", "TUNAI"), bayar)

        transaksi = self._dao.insert(Transaksi.dari_keranjang(keranjang, kasir, pembayaran))
        transaksi = self._dao.get_by_id(transaksi.id_transaksi)   # baca ulang dari database

        hasil = {"transaksi": self._detail_dict(transaksi),
                 "struk": self._struk.susun_teks(transaksi), "file_struk": None}
        try:
            hasil["file_struk"] = self._struk.cetak_ke_file(transaksi, config.STRUK_DIR)
        except OSError as e:  # gagal menulis file tidak membatalkan transaksi
            log.error("Gagal menulis struk: %s", e)
            hasil["peringatan"] = "Transaksi tersimpan, tetapi file struk gagal dibuat."
        return hasil

    @staticmethod
    def _detail_dict(t):
        data = t.to_dict()
        data["detail"] = [
            {"id_produk": d.produk.id_produk, "nama_produk": d.produk.nama_produk,
             "harga_satuan": d.harga_satuan, "jumlah": d.jumlah, "subtotal": d.subtotal}
            for d in t.daftar_detail]
        del data["daftar_detail"]
        return data

    def _boleh_lihat(self, t, user):
        if user.get_hak_akses() != "ADMIN" and t.kasir.id_user != user.id_user:
            raise ForbiddenError("Anda hanya dapat melihat transaksi milik sendiri.")

    def daftar(self, user):
        data = (self._dao.get_all() if user.get_hak_akses() == "ADMIN"
                else self._dao.get_by_kasir(user.id_user))
        return [t.to_dict() for t in data]

    def detail(self, id_transaksi, user):
        t = self._dao.get_by_id(id_transaksi)
        if t is None:
            raise NotFoundError("Transaksi tidak ditemukan.")
        self._boleh_lihat(t, user)
        return t

    def laporan(self):
        return self._dao.laporan()


def buat_blueprint(ctrl):
    bp = Blueprint("transaksi", __name__, url_prefix="/api")

    @bp.post("/transaksi")
    @login_required
    def checkout():
        return jsonify(ctrl.checkout(request.get_json(silent=True) or {},
                                     pengguna_saat_ini())), 201

    @bp.get("/transaksi")
    @login_required
    def daftar():
        return jsonify(ctrl.daftar(pengguna_saat_ini()))

    @bp.get("/transaksi/<int:id_transaksi>")
    @login_required
    def detail(id_transaksi):
        t = ctrl.detail(id_transaksi, pengguna_saat_ini())
        return jsonify(TransaksiController._detail_dict(t))

    @bp.get("/transaksi/<int:id_transaksi>/struk")
    @login_required
    def struk(id_transaksi):
        t = ctrl.detail(id_transaksi, pengguna_saat_ini())
        teks = StrukWriter().susun_teks(t)
        return Response(teks, mimetype="text/plain; charset=utf-8",
                        headers={"Content-Disposition":
                                 f"attachment; filename=struk_{t.kode_transaksi}.txt"})

    @bp.get("/laporan")
    @role_required("ADMIN")
    def laporan():
        return jsonify(ctrl.laporan())

    return bp
