# Product Catalog API

A containerized, asynchronous REST API for managing a product catalog. The project demonstrates enterprise-oriented backend design using the **Repository Pattern**, the **Unit of Work Pattern**, **SQLAlchemy 2.0 async ORM**, **FastAPI**, **PostgreSQL**, and **Docker Compose**.

## Architecture

The application is split into clear layers:

- **API Layer** (`src/api/`): HTTP routing, request validation, and dependency injection
- **Service Layer** (`src/services/`): Business orchestration and domain exceptions
- **Data Access Layer** (`src/data_access/`): Repository interfaces, SQLAlchemy implementations, and Unit of Work transaction management
- **Model Layer** (`src/models/`): SQLAlchemy ORM entities
- **Configuration** (`config/`): Environment-driven settings

### Why Repository and Unit of Work?

Direct database access inside route handlers tightly couples HTTP logic to PostgreSQL and makes unit testing difficult. The Repository Pattern introduces an abstraction (`AbstractProductRepository`) so services interact with a stable contract rather than raw SQLAlchemy queries.

The Unit of Work (`SQLAlchemyUnitOfWork`) manages the async session lifecycle and transaction boundaries. Repositories perform CRUD operations without committing; the Unit of Work commits on success and rolls back on failure.

**Tradeoffs:**

- **Pros**: Improved testability, cleaner separation of concerns, easier future swaps (cache layers, alternate stores)
- **Cons**: More boilerplate for a small CRUD API, but this scales better as business rules grow

## Tech Stack

- Python 3.11
- FastAPI + Uvicorn
- SQLAlchemy 2.0 (async) + asyncpg
- PostgreSQL 13+
- Pydantic v2
- Docker + Docker Compose
- pytest + httpx

## Project Structure

```text
.
├── config/
│   └── settings.py
├── src/
│   ├── api/
│   ├── data_access/
│   ├── models/
│   ├── services/
│   └── main.py
├── tests/
│   ├── test_repository.py
│   └── test_api.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Getting Started

### 1. Configure environment variables

Copy the template and adjust if needed:

```bash
cp .env.example .env
```

Required variables:

- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`
- `API_PORT`

The application builds the async database URL dynamically:

```text
postgresql+asyncpg://user:password@host:port/dbname
```

### 2. Run with Docker Compose

Build and start the API and PostgreSQL containers:

```bash
docker-compose up --build
```

The API is available at:

```text
http://localhost:8000
```

Health check:

```bash
curl http://localhost:8000/health
```

Interactive docs:

```text
http://localhost:8000/docs
```

### 3. API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/products` | Create product |
| GET | `/products` | List products |
| GET | `/products/{id}` | Get product by UUID |
| PUT | `/products/{id}` | Update product |
| DELETE | `/products/{id}` | Delete product |

### Example Request

```bash
curl -X POST http://localhost:8000/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Wireless Mouse",
    "description": "Ergonomic wireless mouse",
    "price": 29.99,
    "stock_quantity": 100
  }'
```

## Validation Rules

- `name`: required, non-empty, unique
- `price`: required, must be greater than 0
- `stock_quantity`: required, must be 0 or greater
- Invalid payloads return `400 Bad Request` with field-level error details

## Testing

### Unit tests (repository layer)

These tests mock the SQLAlchemy `AsyncSession` and verify repository behavior without a live database:

```bash
pip install -r requirements.txt
pytest tests/test_repository.py -v
```

### Integration tests (API layer)

Integration tests require a running PostgreSQL instance. The easiest path is to start Docker Compose first:

```bash
docker-compose up -d db
```

Set local database host for tests outside the app container:

```bash
# PowerShell
$env:DB_HOST="localhost"
$env:DB_PORT="5433"
pytest tests/test_api.py -v
```

Note: Docker Compose maps PostgreSQL to host port **5433** (not 5432) to avoid conflicts with a locally installed PostgreSQL instance.

Or run all tests:

```bash
pytest -v
```

To skip integration tests:

```bash
$env:SKIP_INTEGRATION_TESTS="1"
pytest -v
```

## Error Handling

- `400 Bad Request`: validation failures and duplicate product names
- `404 Not Found`: missing product UUID
- `500 Internal Server Error`: unexpected exceptions with a safe JSON response (no stack traces exposed)

## Database Schema Bootstrapping

For this project scope, tables are created on startup using:

```python
Base.metadata.create_all()
```

Production systems should use Alembic migrations for schema evolution.

## Design Notes

- All database operations are asynchronous via `AsyncSession` and `asyncpg`
- Repositories never call `commit()`; transaction control belongs to the Unit of Work
- UUID primary keys prevent predictable ID enumeration
- Docker Compose includes a PostgreSQL health check so the API waits for database readiness
- The Dockerfile uses a multi-stage build with a slim Python base image for a smaller attack surface

## License

This project was created as a learning exercise for backend architecture and containerization.
