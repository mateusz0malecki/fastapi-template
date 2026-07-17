from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from auth.validate_user import get_current_user
from db.session import get_db
from routers import _401
from settings import get_settings

env = get_settings()
router = APIRouter(prefix=f"{env.root_path}/health", tags=["Health"])

DbSession = Annotated[AsyncSession, Depends(get_db)]


async def _check_database(db: AsyncSession) -> bool:
    """Return True if the database answers a trivial query."""
    try:
        await db.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user)],
    summary="Health check",
    responses=_401,
)
async def health_check(db: DbSession):
    """Return the health status of the API and its database connection. **Authentication required.**"""
    return {"status": "ok", "database": "up" if await _check_database(db) else "down"}
