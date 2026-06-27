from collections.abc import Callable
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from src.data_access.unit_of_work import AbstractUnitOfWork
from src.models.product import Product


class ProductNotFoundError(Exception):
    pass


class DuplicateProductNameError(Exception):
    pass


class ProductService:
    def __init__(self, uow_factory: Callable[[], AbstractUnitOfWork]) -> None:
        self._uow_factory = uow_factory

    async def create_product(
        self,
        name: str,
        description: str | None,
        price: float,
        stock_quantity: int,
    ) -> Product:
        product = Product(
            name=name,
            description=description,
            price=price,
            stock_quantity=stock_quantity,
        )
        try:
            async with self._uow_factory() as uow:
                created = await uow.products.add(product)
                return created
        except IntegrityError as exc:
            raise DuplicateProductNameError("Product name must be unique") from exc

    async def list_products(self) -> list[Product]:
        async with self._uow_factory() as uow:
            return await uow.products.get_all()

    async def get_product(self, product_id: UUID) -> Product:
        async with self._uow_factory() as uow:
            product = await uow.products.get_by_id(product_id)
            if product is None:
                raise ProductNotFoundError(f"Product {product_id} not found")
            return product

    async def update_product(
        self,
        product_id: UUID,
        name: str,
        description: str | None,
        price: float,
        stock_quantity: int,
    ) -> Product:
        try:
            async with self._uow_factory() as uow:
                product = await uow.products.get_by_id(product_id)
                if product is None:
                    raise ProductNotFoundError(f"Product {product_id} not found")

                product.name = name
                product.description = description
                product.price = price
                product.stock_quantity = stock_quantity
                return await uow.products.update(product)
        except IntegrityError as exc:
            raise DuplicateProductNameError("Product name must be unique") from exc

    async def delete_product(self, product_id: UUID) -> None:
        async with self._uow_factory() as uow:
            product = await uow.products.get_by_id(product_id)
            if product is None:
                raise ProductNotFoundError(f"Product {product_id} not found")
            await uow.products.delete(product)
