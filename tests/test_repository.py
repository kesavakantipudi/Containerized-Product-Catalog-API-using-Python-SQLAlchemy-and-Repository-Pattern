from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.data_access.sqlalchemy_product_repository import SQLAlchemyProductRepository
from src.models.product import Product


@pytest.fixture
def mock_session() -> AsyncMock:
    session = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def repository(mock_session: AsyncMock) -> SQLAlchemyProductRepository:
    return SQLAlchemyProductRepository(mock_session)


@pytest.mark.asyncio
async def test_add_calls_session_add_without_commit(
    repository: SQLAlchemyProductRepository,
    mock_session: AsyncMock,
) -> None:
    product = Product(
        name="Test Widget",
        description="A test product",
        price=19.99,
        stock_quantity=10,
    )

    refreshed_product = Product(
        id=uuid4(),
        name=product.name,
        description=product.description,
        price=product.price,
        stock_quantity=product.stock_quantity,
    )
    mock_session.refresh.side_effect = lambda instance: setattr(instance, "id", refreshed_product.id)

    result = await repository.add(product)

    mock_session.add.assert_called_once_with(product)
    mock_session.flush.assert_awaited_once()
    mock_session.refresh.assert_awaited_once_with(product)
    mock_session.commit.assert_not_called()
    assert result.name == "Test Widget"


@pytest.mark.asyncio
async def test_get_by_id_executes_select_query(
    repository: SQLAlchemyProductRepository,
    mock_session: AsyncMock,
) -> None:
    product_id = uuid4()
    expected = Product(
        id=product_id,
        name="Existing Product",
        description=None,
        price=5.0,
        stock_quantity=1,
    )

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = expected
    mock_session.execute.return_value = mock_result

    result = await repository.get_by_id(product_id)

    mock_session.execute.assert_awaited_once()
    mock_session.commit.assert_not_called()
    assert result == expected


@pytest.mark.asyncio
async def test_get_all_executes_select_query(
    repository: SQLAlchemyProductRepository,
    mock_session: AsyncMock,
) -> None:
    products = [
        Product(id=uuid4(), name="A", description=None, price=1.0, stock_quantity=1),
        Product(id=uuid4(), name="B", description=None, price=2.0, stock_quantity=2),
    ]

    mock_scalars = MagicMock()
    mock_scalars.all.return_value = products
    mock_result = MagicMock()
    mock_result.scalars.return_value = mock_scalars
    mock_session.execute.return_value = mock_result

    result = await repository.get_all()

    mock_session.execute.assert_awaited_once()
    mock_session.commit.assert_not_called()
    assert result == products


@pytest.mark.asyncio
async def test_update_flushes_without_commit(
    repository: SQLAlchemyProductRepository,
    mock_session: AsyncMock,
) -> None:
    product = Product(
        id=uuid4(),
        name="Updated",
        description="Changed",
        price=12.5,
        stock_quantity=3,
    )

    result = await repository.update(product)

    mock_session.add.assert_called_once_with(product)
    mock_session.flush.assert_awaited_once()
    mock_session.refresh.assert_awaited_once_with(product)
    mock_session.commit.assert_not_called()
    assert result is product


@pytest.mark.asyncio
async def test_delete_flushes_without_commit(
    repository: SQLAlchemyProductRepository,
    mock_session: AsyncMock,
) -> None:
    product = Product(
        id=uuid4(),
        name="Delete Me",
        description=None,
        price=3.0,
        stock_quantity=0,
    )

    await repository.delete(product)

    mock_session.delete.assert_awaited_once_with(product)
    mock_session.flush.assert_awaited_once()
    mock_session.commit.assert_not_called()
