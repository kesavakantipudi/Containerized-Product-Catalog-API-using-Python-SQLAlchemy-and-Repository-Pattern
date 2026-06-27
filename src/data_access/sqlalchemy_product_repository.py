from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.data_access.product_repository import AbstractProductRepository
from src.models.product import Product


class SQLAlchemyProductRepository(AbstractProductRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, product: Product) -> Product:
        self._session.add(product)
        await self._session.flush()
        await self._session.refresh(product)
        return product

    async def get_by_id(self, product_id: UUID) -> Product | None:
        result = await self._session.execute(
            select(Product).where(Product.id == product_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Product]:
        result = await self._session.execute(select(Product).order_by(Product.created_at))
        return list(result.scalars().all())

    async def update(self, product: Product) -> Product:
        product.updated_at = datetime.now(timezone.utc)
        self._session.add(product)
        await self._session.flush()
        await self._session.refresh(product)
        return product

    async def delete(self, product: Product) -> None:
        await self._session.delete(product)
        await self._session.flush()
