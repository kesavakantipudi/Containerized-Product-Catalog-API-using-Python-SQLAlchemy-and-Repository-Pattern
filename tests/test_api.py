import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    assert response.json() == {"status": "healthy"}


@pytest.mark.asyncio
async def test_product_crud_flow(client: AsyncClient) -> None:
    create_payload = {
        "name": "Integration Test Product",
        "description": "Created during integration testing",
        "price": 49.99,
        "stock_quantity": 25,
    }

    create_response = await client.post("/products", json=create_payload)
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["name"] == create_payload["name"]
    assert created["description"] == create_payload["description"]
    assert float(created["price"]) == create_payload["price"]
    assert created["stock_quantity"] == create_payload["stock_quantity"]
    assert "id" in created
    assert "created_at" in created
    assert "updated_at" in created

    product_id = created["id"]

    get_response = await client.get(f"/products/{product_id}")
    assert get_response.status_code == 200
    fetched = get_response.json()
    assert fetched["id"] == product_id
    assert fetched["name"] == create_payload["name"]

    update_payload = {
        "name": "Updated Integration Product",
        "description": "Updated description",
        "price": 59.99,
        "stock_quantity": 20,
    }
    update_response = await client.put(f"/products/{product_id}", json=update_payload)
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["name"] == update_payload["name"]
    assert float(updated["price"]) == update_payload["price"]

    list_response = await client.get("/products")
    assert list_response.status_code == 200
    products = list_response.json()
    assert any(item["id"] == product_id for item in products)

    delete_response = await client.delete(f"/products/{product_id}")
    assert delete_response.status_code == 204

    missing_response = await client.get(f"/products/{product_id}")
    assert missing_response.status_code == 404
    assert "error" in missing_response.json()


@pytest.mark.asyncio
async def test_create_product_validation_errors(client: AsyncClient) -> None:
    invalid_payload = {
        "name": "",
        "price": -1,
        "stock_quantity": -5,
    }

    response = await client.post("/products", json=invalid_payload)
    assert response.status_code == 400
    body = response.json()
    assert "errors" in body
    fields = {error["field"] for error in body["errors"]}
    assert "name" in fields
    assert "price" in fields
    assert "stock_quantity" in fields


@pytest.mark.asyncio
async def test_get_nonexistent_product_returns_404(client: AsyncClient) -> None:
    response = await client.get("/products/00000000-0000-0000-0000-000000000099")
    assert response.status_code == 404
