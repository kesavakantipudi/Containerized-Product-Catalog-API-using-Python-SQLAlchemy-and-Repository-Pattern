from functools import lru_cache

from config.settings import get_settings
from src.data_access.sqlalchemy_unit_of_work import SQLAlchemyUnitOfWork
from src.services.product_service import ProductService


class UnitOfWorkFactory:
    def __init__(self, db_url: str) -> None:
        self._db_url = db_url

    def __call__(self) -> SQLAlchemyUnitOfWork:
        return SQLAlchemyUnitOfWork(self._db_url)


@lru_cache
def get_product_service() -> ProductService:
    settings = get_settings()
    uow_factory = UnitOfWorkFactory(settings.database_url)
    return ProductService(uow_factory)
