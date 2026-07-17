import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import UserModel
from utils.exceptions import EntityNotFound
from utils.queries import apply_limit_offset, apply_sort


def _apply_filters(query, only_active: bool):
    if only_active:
        query = query.filter(UserModel.is_active.is_(True))
    return query


async def get_user_by_email(db: AsyncSession, email: str, error_if_not_found: bool = True) -> UserModel | None:
    result = await db.execute(select(UserModel).filter(UserModel.email == email))
    user = result.scalar_one_or_none()
    if not user and error_if_not_found:
        raise EntityNotFound(entity_name="User", entity_id=email)
    return user


async def get_user_by_id(
    db: AsyncSession, user_id: str | uuid.UUID, error_if_not_found: bool = True
) -> UserModel | None:
    result = await db.execute(select(UserModel).filter(UserModel.id == uuid.UUID(str(user_id))))
    user = result.scalar_one_or_none()
    if not user and error_if_not_found:
        raise EntityNotFound(entity_name="User", entity_id=str(user_id))
    return user


async def get_all_users(
    db: AsyncSession,
    offset: int = None,
    limit: int = None,
    sort: str = "-created_at",
    only_active: bool = False,
) -> list[UserModel]:
    query = select(UserModel)
    query = _apply_filters(query, only_active)
    query = apply_sort(query, UserModel, sort)
    query = apply_limit_offset(query, offset, limit)
    result = await db.execute(query)
    return list(result.scalars().all())


async def count_all_users(db: AsyncSession, only_active: bool = False) -> int:
    query = select(func.count()).select_from(UserModel)
    query = _apply_filters(query, only_active)
    result = await db.execute(query)
    return result.scalar_one()
