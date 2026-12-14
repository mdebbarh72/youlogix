# YouExpress Backend

Backend API for **YouExpress**, a national parcel delivery management system in Morocco.

## Technology Stack

- **Language:** Python 3.12+
- **Web Framework:** FastAPI + Uvicorn
- **Validation & Settings:** Pydantic 2 & Pydantic Settings
- **Database & ORM:** PostgreSQL, SQLAlchemy 2 (`psycopg` v3), Alembic
- **HTTP Client:** HTTPX
- **Testing & Quality:** Pytest, pytest-cov, Ruff
- **Containerization:** Docker & Docker Compose

## Architecture Overview

YouExpress uses a **modular monolithic** architecture organized by business feature, following a lightweight Clean Architecture flow:

`Router → Service → Repository → Database`

See [docs/architecture.md](docs/architecture.md) for details.

## Folder Structure

```text
youexpress/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── core/                # Config, database, logging, exceptions, dependencies
│   ├── api/v1/              # API v1 root router
│   ├── modules/             # Feature modules (clients, recipients, couriers, zones, parcels, tracking, chatbot)
│   └── shared/              # Shared utilities (pagination, etc.)
├── alembic/                 # Database migrations
├── tests/                   # Unit and integration tests
├── docs/                    # Architecture documentation
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── requirements.txt
```

## Prerequisites

- Docker and Docker Compose
- Python 3.12+ (for local development without Docker)

## Environment Configuration

1. Copy `.env.example` to `.env` (already initialized for local development):
   ```bash
   cp .env.example .env
   ```
2. Update the environment variables in `.env` as needed (especially `LLM_API_URL`, `LLM_API_KEY`, and `LLM_MODEL` when configuring the chatbot).
3. If running Uvicorn directly on your host machine instead of inside Docker, change the host in `DATABASE_URL` from `db` to `localhost`.

## Running with Docker

Start PostgreSQL and the API container:

```bash
docker compose up --build -d
```

Start only PostgreSQL for local Python development:

```bash
docker compose up -d db
```

Stop services:

```bash
docker compose down
```

## API Documentation

Once the application is implemented and running, interactive API documentation will be available at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
