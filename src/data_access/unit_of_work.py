from abc import ABC, abstractmethod

from src.data_access.product_repository import AbstractProductRepository


class AbstractUnitOfWork(ABC):
    products: AbstractProductRepository

    @abstractmethod
    async def __aenter__(self) -> "AbstractUnitOfWork":
        pass

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        pass

    @abstractmethod
    async def commit(self) -> None:
        pass

    @abstractmethod
    async def rollback(self) -> None:
        pass
