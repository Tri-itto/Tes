"""Dekorator login dan hak akses berdasarkan peran (Admin / Kasir)."""
from functools import wraps

from flask import g

from util.errors import AuthError, ForbiddenError


def pengguna_saat_ini():
    return getattr(g, "user", None)


def login_required(fungsi):
    @wraps(fungsi)
    def pembungkus(*args, **kwargs):
        if pengguna_saat_ini() is None:
            raise AuthError("Silakan login terlebih dahulu.")
        return fungsi(*args, **kwargs)
    return pembungkus


def role_required(*peran):
    def dekorator(fungsi):
        @wraps(fungsi)
        @login_required
        def pembungkus(*args, **kwargs):
            if pengguna_saat_ini().get_hak_akses() not in peran:
                raise ForbiddenError("Anda tidak memiliki akses ke fitur ini.")
            return fungsi(*args, **kwargs)
        return pembungkus
    return dekorator
