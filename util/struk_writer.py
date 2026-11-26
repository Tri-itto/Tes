"""StrukWriter: menulis struk transaksi ke file teks (.txt).

Contoh penerapan file handling: open() dengan 'with', encoding UTF-8,
dan penanganan error OSError oleh pemanggil.
"""
import os

from models.transaksi import format_rupiah


class StrukWriter:
    GARIS = "-" * 34

    def susun_teks(self, t):
        baris = [
            "===== CANTEEN CAMP =====",
            f"Kode      : {t.kode_transaksi}",
            f"Tanggal   : {t.tanggal}",
            f"Kasir     : {t.kasir.nama_lengkap}",
            self.GARIS,
        ]
        for d in t.daftar_detail:
            baris.append(f"{d.produk.nama_produk} x{d.jumlah} = {format_rupiah(d.hitung_subtotal())}")
        baris += [
            self.GARIS,
            f"Total     : {format_rupiah(t.total)}",
            f"Metode    : {t.pembayaran.metode}",
            f"Bayar     : {format_rupiah(t.pembayaran.bayar)}",
            f"Kembalian : {format_rupiah(t.pembayaran.kembalian)}",
            self.GARIS,
            "Terima kasih!",
        ]
        return "\n".join(baris) + "\n"

    def cetak_ke_file(self, t, folder):
        """Menulis struk ke folder tujuan dan mengembalikan path file-nya."""
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"struk_{t.kode_transaksi}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.susun_teks(t))
        return path
