"""KoneksiDB: penerapan pola Singleton.

Seluruh DAO memakai SATU objek koneksi yang sama. Pemanggilan KoneksiDB()
berkali-kali selalu mengembalikan objek yang sama.
"""
import os
import sqlite3
import threading
from contextlib import contextmanager

import config
from util.errors import ConflictError


class KoneksiDB:
    _instance = None
    _guard = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._guard:
                if cls._instance is None:
                    obj = super().__new__(cls)
                    obj._buka_koneksi()
                    cls._instance = obj
        return cls._instance

    # ---- siklus hidup koneksi ----
    def _buka_koneksi(self):
        folder = os.path.dirname(config.DB_PATH)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self._conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._lock = threading.RLock()
        self._depth = 0

    @classmethod
    def get_instance(cls):
        return cls()

    @classmethod
    def reset(cls):
        """Menutup koneksi dan menghapus instance (dipakai saat pengujian)."""
        with cls._guard:
            if cls._instance is not None:
                cls._instance._conn.close()
                cls._instance = None

    def get_connection(self):
        return self._conn

    # ---- transaksi database (commit / rollback) ----
    @contextmanager
    def transaction(self):
        """Semua perintah di dalam blok `with` berhasil semua atau dibatalkan semua.

        Boleh dipanggil bersarang: commit hanya dilakukan oleh blok terluar.
        """
        with self._lock:
            terluar = self._depth == 0
            self._depth += 1
            try:
                yield self._conn
                if terluar:
                    self._conn.commit()
            except Exception:
                if terluar:
                    self._conn.rollback()
                raise
            finally:
                self._depth -= 1

    # ---- perintah SQL ----
    def execute(self, sql, params=()):
        with self.transaction() as conn:
            try:
                return conn.execute(sql, params)
            except sqlite3.IntegrityError as e:
                raise ConflictError(self._pesan_integritas(str(e)))

    def fetch_all(self, sql, params=()):
        with self._lock:
            return self._conn.execute(sql, params).fetchall()

    def fetch_one(self, sql, params=()):
        with self._lock:
            return self._conn.execute(sql, params).fetchone()

    def init_schema(self):
        with open(config.SCHEMA_PATH, encoding="utf-8") as f:
            script = f.read()
        with self._lock:
            self._conn.executescript(script)
            self._conn.commit()

    @staticmethod
    def _pesan_integritas(detail):
        if "UNIQUE" in detail:
            kolom = detail.split(":")[-1].strip().split(".")[-1]
            return f"Data duplikat: nilai pada '{kolom}' sudah dipakai."
        if "FOREIGN KEY" in detail:
            return "Data tidak dapat diubah atau dihapus karena masih dipakai data lain."
        return "Data tidak valid (melanggar aturan database)."
