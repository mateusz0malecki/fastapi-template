# Backend - FastAPI Template

Asynchronous FastAPI backend with user management.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/) - a fast Python package manager

## Installation

### Create the virtual environment

```bash
cd backend

# uv automatically creates a virtual environment on the first `uv sync`
uv sync
```

### Environment configuration

Copy the example file and adjust the values:

```bash
cp src/.env.example src/.env
```

The real `src/.env` is git-ignored. Configure at least:

- `POSTGRES__*` - PostgreSQL connection
- `JWT__ACCESS_TOKEN_SECRET` - secret used to sign JWT tokens
- `ADMIN_EMAIL` / `ADMIN_PASSWORD` - default administrator account (created by the first migration)

Nested variables use the `__` delimiter (e.g. `POSTGRES__HOST`).

## Running

### Docker Compose

```bash
cd ..
docker compose -p template -f ./docker/compose.yaml --env-file=./backend/src/.env up --build
```

### Locally

```bash
cd backend/src
uv run python run.py
```

## Tests

```bash
cd backend
uv run pytest
```

### Running a specific file / test

```bash
uv run pytest tests/routers/test_users.py
uv run pytest tests/routers/test_auth.py::test_login
uv run pytest -v tests/
```

## Pre-commit hooks

The project uses ruff for linting and formatting.

```bash
# Install the pre-commit hooks
uv run pre-commit install

# Run manually
uv run pre-commit run --all-files
```

### Ruff - linting and formatting

```bash
uv run ruff format .          # format
uv run ruff check --fix .     # lint + auto-fix
uv run ruff check .           # check without changes
```

## Project structure

```
backend/
├── src/
│   ├── alembic/              # Database migrations
│   ├── alembic.ini           # Alembic configuration
│   ├── auth/                 # Authentication (hashing, JWT, user validation)
│   ├── db/                   # Database session, models and queries
│   │   ├── session.py        # Async engine + Base + get_db
│   │   ├── models/           # SQLAlchemy models
│   │   └── queries/          # Database queries
│   ├── routers/              # API endpoints
│   ├── schemas/              # Pydantic schemas
│   ├── utils/                # Helpers (exceptions, mixins, trace)
│   ├── logging.yaml          # Logging configuration
│   ├── main.py               # FastAPI application
│   ├── settings.py           # Application configuration (pydantic-settings)
│   └── run.py                # uvicorn entry point
├── tests/                    # Tests (async, aiosqlite); layout mirrors src/
│   ├── conftest.py           # Shared fixtures
│   └── routers/              # Tests for src/routers/
├── pyproject.toml            # Dependencies and configuration
└── uv.lock                   # Locked dependencies
```

## API endpoints

| Router | Description |
|--------|-------------|
| `/auth/login` | Log in (email + password) and obtain a JWT token |
| `/auth/register` | Register a new user |
| `/users/*` | User management (list, edit, deactivate, delete) |
| `/health` | API and database health check (authentication required) |

> All paths are prefixed with `ROOT_PATH` (default `/api/v1`).

## Database

### Alembic migrations

```bash
cd backend/src

# Create a new migration
uv run alembic revision --rev-id "00002" --autogenerate -m "Description of changes"

# Apply migrations
uv run alembic upgrade head

# Revert one migration
uv run alembic downgrade -1

# Migration status
uv run alembic history
uv run alembic current
```

Migrations run automatically on application startup (`main.lifespan`).

## Dependencies

Main dependencies:

- **FastAPI** - API framework
- **SQLAlchemy 2.0 (async)** - ORM
- **asyncpg** - async PostgreSQL driver (`psycopg2` is used for migrations)
- **Alembic** - database migrations
- **Pydantic / pydantic-settings** - data validation and configuration
- **python-jose** - JWT tokens
- **passlib[bcrypt]** - password hashing

Add a new dependency:

```bash
uv add <package-name>
```

Add a development dependency:

```bash
uv add --dev <package-name>
```

## Logging

Logging is configured in `src/logging.yaml`. The default level is `INFO`.
Every request gets a `trace_id` (visible in logs and in the `x-trace-id` response header).
