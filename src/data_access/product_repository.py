from abc import ABC, abstractmethod
from uuid import UUID

from src.models.product import Product


class AbstractProductRepository(ABC):
    @abstractmethod
    async def add(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def get_by_id(self, product_id: UUID) -> Product | None:
        pass

    @abstractmethod
    async def get_all(self) -> list[Product]:
        pass

    @abstractmethod
    async def update(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def delete(self, product: Product) -> None:
        pass
