"""Kelas dasar untuk model: mengubah objek menjadi dict (untuk JSON)."""


class Serializable:
    """Mixin: to_dict() mengumpulkan semua @property (getter) milik objek."""

    _disembunyikan = ()

    def to_dict(self):
        hasil = {}
        for kelas in type(self).__mro__:
            for nama, nilai in vars(kelas).items():
                if isinstance(nilai, property) and nama not in self._disembunyikan:
                    hasil.setdefault(nama, getattr(self, nama))
        return {k: self._ke_dict(v) for k, v in hasil.items()}

    @staticmethod
    def _ke_dict(nilai):
        if isinstance(nilai, Serializable):
            return nilai.to_dict()
        if isinstance(nilai, (list, tuple)):
            return [Serializable._ke_dict(x) for x in nilai]
        return nilai
