import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.data_access.product_repository import AbstractProductRepository
from src.data_access.sqlalchemy_product_repository import SQLAlchemyProductRepository
from src.data_access.unit_of_work import AbstractUnitOfWork

logger = logging.getLogger(__name__)


class SQLAlchemyUnitOfWork(AbstractUnitOfWork):
    def __init__(self, db_url: str) -> None:
        self._engine = create_async_engine(db_url, echo=False)
        self._session_factory = async_sessionmaker(
            bind=self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )
        self._session: AsyncSession | None = None
        self.products: AbstractProductRepository

    async def __aenter__(self) -> "SQLAlchemyUnitOfWork":
        self._session = self._session_factory()
        self.products = SQLAlchemyProductRepository(self._session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._session is None:
            return

        try:
            if exc_type is not None:
                await self.rollback()
            else:
                try:
                    await self.commit()
                except Exception:
                    await self.rollback()
                    raise
        finally:
            await self._session.close()

    async def commit(self) -> None:
        if self._session is not None:
            await self._session.commit()

    async def rollback(self) -> None:
        if self._session is not None:
            await self._session.rollback()


async def wait_for_database(db_url: str, retries: int = 30, delay: float = 1.0) -> None:
    """Retry database connectivity until PostgreSQL is ready."""
    last_error: Exception | None = None
    for attempt in range(retries):
        engine = create_async_engine(db_url, echo=False)
        try:
            async with engine.begin() as conn:
                await conn.run_sync(lambda _: None)
            await engine.dispose()
            return
        except Exception as exc:
            last_error = exc
            await engine.dispose()
            logger.warning(
                "Database not ready (attempt %s/%s): %s",
                attempt + 1,
                retries,
                exc,
            )
            await asyncio.sleep(delay)

    raise RuntimeError("Unable to connect to the database") from last_error
