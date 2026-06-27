import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from config.settings import get_settings
from src.api.routes import router
from src.data_access.sqlalchemy_unit_of_work import wait_for_database
from src.models.base import Base
from src.services.product_service import DuplicateProductNameError, ProductNotFoundError
from sqlalchemy.ext.asyncio import create_async_engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    await wait_for_database(settings.database_url)

    engine = create_async_engine(settings.database_url, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()

    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Product Catalog API",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.include_router(router)

    @app.exception_handler(ProductNotFoundError)
    async def product_not_found_handler(
        _request: Request,
        exc: ProductNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": str(exc)},
        )

    @app.exception_handler(DuplicateProductNameError)
    async def duplicate_name_handler(
        _request: Request,
        exc: DuplicateProductNameError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": str(exc)},
        )

    @app.exception_handler(RequestValidationError)
    async def request_validation_handler(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"errors": _format_validation_errors(exc.errors())},
        )

    @app.exception_handler(ValidationError)
    async def pydantic_validation_handler(
        _request: Request,
        exc: ValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"errors": _format_validation_errors(exc.errors())},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        _request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception("Unhandled exception: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "An unexpected internal server error occurred."},
        )

    return app


def _format_validation_errors(errors: list[dict]) -> list[dict]:
    formatted: list[dict] = []
    for error in errors:
        loc = error.get("loc", ())
        field = ".".join(str(part) for part in loc if part != "body")
        formatted.append(
            {
                "field": field or "body",
                "message": error.get("msg", "Invalid value"),
            }
        )
    return formatted


app = create_app()
