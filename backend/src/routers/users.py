from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from auth.validate_user import CurrentUser, get_admin
from db.queries import count_all_users, get_all_users, get_user_by_id
from db.session import get_db
from routers import _401, _403, _404
from schemas import user_schemas
from settings import get_settings
from utils.exceptions import EntityConflict

env = get_settings()
router = APIRouter(prefix=f"{env.root_path}/users", tags=["Users"])

DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.get(
    "",
    response_model=user_schemas.UserPagination,
    status_code=status.HTTP_200_OK,
    summary="List users",
    responses=_401,
)
async def read_all_users(
    db: DbSession,
    current_user: CurrentUser,
    params: Annotated[user_schemas.UserPaginationParams, Query()],
):
    """
    Return a paginated list of users. **Authentication required.**

    Regular users only see active accounts; admins see all accounts.
    """
    only_active = not current_user.is_admin
    offset = (params.page - 1) * params.page_size
    users = await get_all_users(db=db, offset=offset, limit=params.page_size, sort=params.sort, only_active=only_active)
    count = await count_all_users(db=db, only_active=only_active)
    return user_schemas.UserPagination(
        instances=users, prefix=f"{env.root_path}/users", count=count, page=params.page, page_size=params.page_size
    )


@router.get(
    "/self",
    response_model=user_schemas.UserDetail,
    status_code=status.HTTP_200_OK,
    summary="Get the current user",
    responses=_401,
)
async def read_current_user(current_user: CurrentUser):
    """Return information about the currently authenticated user."""
    return current_user


@router.put(
    "/self",
    response_model=user_schemas.UserDetail,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Edit the current user",
    responses={**_401, 400: {"description": "The given email is already in use."}},
)
async def edit_current_user(
    db: DbSession,
    current_user: CurrentUser,
    request: user_schemas.UserEdit,
):
    """
    Edit the current user's email and/or password. **Authentication required.**

    ### Request body
    | Field | Type | Required | Constraints |
    |---|---|---|---|
    | `email` | string | no | unique, valid email format |
    | `password` | string | no | min 8 chars, at least 1 letter and 1 digit |
    | `repeat_password` | string | no | must match `password` |
    """
    user = await get_user_by_id(db=db, user_id=current_user.id)
    if request.email:
        user.email = request.email
    if request.password:
        user.password = request.password
    try:
        await db.commit()
        await db.refresh(user)
        return user
    except IntegrityError:
        await db.rollback()
        raise EntityConflict(f"User with email '{request.email}' already exists.")


@router.get(
    "/{user_id}",
    response_model=user_schemas.UserDetail,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_admin)],
    summary="Get a user by id",
    responses={**_401, **_403, **_404},
)
async def read_user(db: DbSession, user_id: str):
    """Return information about a user. **Admin authentication required.**"""
    return await get_user_by_id(db=db, user_id=user_id)


@router.patch(
    "/{user_id}/admin",
    response_model=user_schemas.UserDetail,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(get_admin)],
    summary="Toggle a user's admin status",
    responses={**_401, **_403, **_404},
)
async def edit_user_admin_status(db: DbSession, user_id: str):
    """Toggle the `is_admin` flag of a user. **Admin authentication required.**"""
    user = await get_user_by_id(db=db, user_id=user_id)
    user.is_admin = not user.is_admin
    await db.commit()
    await db.refresh(user)
    return user


@router.patch(
    "/{user_id}/deactivate",
    response_model=user_schemas.UserDetail,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(get_admin)],
    summary="Deactivate a user",
    responses={**_401, **_403, **_404},
)
async def deactivate_user(db: DbSession, user_id: str):
    """Deactivate a user account. **Admin authentication required.**"""
    user = await get_user_by_id(db=db, user_id=user_id)
    user.is_active = False
    user.is_admin = False
    await db.commit()
    await db.refresh(user)
    return user


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_admin)],
    summary="Delete a user",
    responses={**_401, **_403, **_404},
)
async def delete_user(db: DbSession, user_id: str):
    """Delete a user. **Admin authentication required.**"""
    user = await get_user_by_id(db=db, user_id=user_id)
    await db.delete(user)
    await db.commit()
