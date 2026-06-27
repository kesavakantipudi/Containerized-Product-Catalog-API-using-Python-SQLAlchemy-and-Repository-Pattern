import os

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine

from config.settings import get_settings
from src.api.dependencies import get_product_service
from src.main import app
from src.models.base import Base


@pytest.fixture(scope="session", autouse=True)
def configure_test_environment() -> None:
    os.environ.setdefault("DB_HOST", "localhost")
    os.environ.setdefault("DB_PORT", "5433")
    get_settings.cache_clear()
    get_product_service.cache_clear()


@pytest.fixture(scope="session")
def database_url() -> str:
    return get_settings().database_url


@pytest.fixture(scope="session")
async def prepare_database(database_url: str):
    if os.getenv("SKIP_INTEGRATION_TESTS", "").lower() in {"1", "true", "yes"}:
        pytest.skip("Integration tests skipped via SKIP_INTEGRATION_TESTS")

    engine = create_async_engine(database_url, echo=False)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)
        yield
    except OSError as exc:
        pytest.skip(f"Database unavailable for integration tests: {exc}")
    except Exception as exc:
        pytest.skip(f"Database unavailable for integration tests: {exc}")
    finally:
        await engine.dispose()


@pytest.fixture
async def client(prepare_database):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client
