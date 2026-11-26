"""Fungsi bantu validasi input dari request JSON."""
from util.errors import ValidationError


def teks(data, kunci, label, maks=100, wajib=True):
    nilai = data.get(kunci)
    if nilai is None or (isinstance(nilai, str) and not nilai.strip()):
        if wajib:
            raise ValidationError(f"{label} wajib diisi.")
        return None
    if not isinstance(nilai, str):
        raise ValidationError(f"{label} harus berupa teks.")
    nilai = nilai.strip()
    if len(nilai) > maks:
        raise ValidationError(f"{label} maksimal {maks} karakter.")
    return nilai


def angka_bulat(data, kunci, label, minimum=0, wajib=True):
    nilai = data.get(kunci)
    if nilai is None or nilai == "":
        if wajib:
            raise ValidationError(f"{label} wajib diisi.")
        return None
    return ke_bulat(nilai, label, minimum)


def ke_bulat(nilai, label, minimum=0):
    if isinstance(nilai, bool):
        raise ValidationError(f"{label} harus berupa angka.")
    try:
        if isinstance(nilai, str):
            nilai = nilai.strip()
        angka = float(nilai)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} harus berupa angka.")
    if angka != int(angka):
        raise ValidationError(f"{label} harus berupa bilangan bulat.")
    angka = int(angka)
    if angka < minimum:
        raise ValidationError(f"{label} minimal {minimum}.")
    return angka
