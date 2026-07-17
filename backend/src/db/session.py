from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from settings import get_settings

env = get_settings()

DB_URI_SYNC = (
    f"postgresql+psycopg2://{env.postgres.username}:{env.postgres.password}@"
    f"{env.postgres.host}:{env.postgres.port}/{env.postgres.database}"
)
DB_URI = (
    f"postgresql+asyncpg://{env.postgres.username}:{env.postgres.password}@"
    f"{env.postgres.host}:{env.postgres.port}/{env.postgres.database}"
)
engine = create_async_engine(DB_URI)
SessionLocal = async_sessionmaker(
    bind=engine, class_=AsyncSession, autocommit=False, autoflush=False, expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
