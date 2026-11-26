"""Exception khusus aplikasi. Setiap exception membawa kode status HTTP."""


class AppError(Exception):
    status_code = 400

    def __init__(self, pesan, status_code=None):
        super().__init__(pesan)
        self.pesan = pesan
        if status_code is not None:
            self.status_code = status_code


class ValidationError(AppError):
    status_code = 400


class AuthError(AppError):
    status_code = 401


class ForbiddenError(AppError):
    status_code = 403


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409
