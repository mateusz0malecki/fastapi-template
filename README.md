# FastAPI Template

Asynchronous FastAPI application template with user management (registration, JWT login, admin roles), ready to run with Docker.

## Architecture

- **Backend**: FastAPI (Python 3.14+, fully asynchronous)
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0 (async) + asyncpg
- **Migrations**: Alembic
- **Package manager**: [uv](https://docs.astral.sh/uv/)

## Main features

- User registration and login (JWT, OAuth2 password flow)
- Roles: regular user / administrator
- User management (paginated listing, editing, deactivation, deletion)
- Health check with database connectivity verification
- Trace ID in logs and response headers

## Project structure

```
fastapi-template/
├── backend/          # FastAPI API server (code lives in backend/src/)
└── docker/           # Docker Compose configuration
```

## Running

```bash
# Configure the environment
cp backend/src/.env.example backend/src/.env
# Edit backend/src/.env and set at least the JWT secret and database credentials

# Start all services
docker compose -p template -f ./docker/compose.yaml --env-file=./backend/src/.env up --build
```

Available services:
- Backend API: http://localhost:8000
- PostgreSQL: localhost:5432

Database migrations (`alembic upgrade head`) run automatically on application startup.
The default administrator account is created by the first migration (`ADMIN_EMAIL` / `ADMIN_PASSWORD` from `.env`).

## API documentation

Once the backend is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

More details: [backend/README.md](backend/README.md).
