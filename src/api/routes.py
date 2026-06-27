from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from src.api.dependencies import get_product_service
from src.api.schemas import ProductCreate, ProductResponse, ProductUpdate
from src.services.product_service import (
    DuplicateProductNameError,
    ProductNotFoundError,
    ProductService,
)

router = APIRouter()


@router.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@router.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["products"],
)
async def create_product(
    payload: ProductCreate,
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    product = await service.create_product(
        name=payload.name,
        description=payload.description,
        price=float(payload.price),
        stock_quantity=payload.stock_quantity,
    )
    return ProductResponse.model_validate(product)


@router.get(
    "/products",
    response_model=list[ProductResponse],
    status_code=status.HTTP_200_OK,
    tags=["products"],
)
async def list_products(
    service: ProductService = Depends(get_product_service),
) -> list[ProductResponse]:
    products = await service.list_products()
    return [ProductResponse.model_validate(product) for product in products]


@router.get(
    "/products/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    tags=["products"],
)
async def get_product(
    product_id: UUID,
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    product = await service.get_product(product_id)
    return ProductResponse.model_validate(product)


@router.put(
    "/products/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    tags=["products"],
)
async def update_product(
    product_id: UUID,
    payload: ProductUpdate,
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    product = await service.update_product(
        product_id=product_id,
        name=payload.name,
        description=payload.description,
        price=float(payload.price),
        stock_quantity=payload.stock_quantity,
    )
    return ProductResponse.model_validate(product)


@router.delete(
    "/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["products"],
)
async def delete_product(
    product_id: UUID,
    service: ProductService = Depends(get_product_service),
) -> Response:
    await service.delete_product(product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
