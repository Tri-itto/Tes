"""BaseDAO: interface generic untuk operasi CRUD (Generics + Abstraction)."""
from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")    # tipe entitas, misal Produk
ID = TypeVar("ID")  # tipe kunci, misal int


class BaseDAO(ABC, Generic[T, ID]):
    @abstractmethod
    def insert(self, obj: T) -> T:
        """Menyimpan objek baru dan mengembalikannya (id sudah terisi)."""

    @abstractmethod
    def update(self, obj: T) -> T:
        """Mengubah data yang sudah ada."""

    @abstractmethod
    def delete(self, id_: ID) -> None:
        """Menghapus data berdasarkan id."""

    @abstractmethod
    def get_by_id(self, id_: ID) -> Optional[T]:
        """Mengambil satu data, atau None bila tidak ada."""

    @abstractmethod
    def get_all(self) -> List[T]:
        """Mengambil semua data."""
