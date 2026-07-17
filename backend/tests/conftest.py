from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from auth.validate_user import get_admin, get_current_user
from db.session import Base, get_db
from main import create_app
from schemas.user_schemas import UserDetail
from utils.exceptions import NotAuthorized

FAKE_DATETIME = datetime(2024, 1, 1, tzinfo=timezone.utc)

SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./test_db.db"
engine = create_async_engine(SQLALCHEMY_DATABASE_URL)


@event.listens_for(engine.sync_engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA busy_timeout=5000")
    cursor.close()


SessionTesting = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)

TEST_ADMIN_ID = UUID("00000000-0000-4000-a000-000000000002")


async def override_admin():
    return UserDetail(
        id=TEST_ADMIN_ID,
        email="email@email.com",
        is_admin=True,
        is_active=True,
        updated_at=FAKE_DATETIME,
        created_at=FAKE_DATETIME,
    )


async def override_admin_fail():
    raise NotAuthorized


@asynccontextmanager
async def noop_lifespan(app):
    yield


def _cleanup_db_files():
    for suffix in ("", "-wal", "-shm", "-journal"):
        Path(f"test_db.db{suffix}").unlink(missing_ok=True)


@pytest_asyncio.fixture(scope="session")
async def db_engine():
    _cleanup_db_files()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    _cleanup_db_files()


@pytest_asyncio.fixture(scope="module")
async def db(db_engine):
    async with SessionTesting() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture(scope="module")
async def client(db):
    async def override_get_db():
        yield db

    app = create_app()
    app.router.lifespan_context = noop_lifespan
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_admin
    app.dependency_overrides[get_admin] = override_admin
    with TestClient(app) as c:
        yield c
