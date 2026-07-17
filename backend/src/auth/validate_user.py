from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from auth.hash import Hash
from auth.jwt import validate_token
from db.models import UserModel
from db.queries import get_user_by_email
from db.session import get_db
from schemas import auth_schemas, user_schemas
from utils.exceptions import NotAuthenticated, NotAuthorized

auth_scheme = HTTPBearer()

DbSession = Annotated[AsyncSession, Depends(get_db)]


async def authenticate_user(body: auth_schemas.LoginRequest, db: AsyncSession) -> UserModel:
    """Authenticate a user with email and password."""
    user = await get_user_by_email(db=db, email=body.email, error_if_not_found=False)
    if not user or not user.is_active:
        raise NotAuthenticated
    if not Hash.verify_password(plain_password=body.password, hashed_password=user.password):
        raise NotAuthenticated
    return user


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(auth_scheme)],
    db: DbSession,
) -> user_schemas.UserDetail:
    """Get the current user from a bearer token."""
    token_data = validate_token(token=credentials.credentials)
    user = await get_user_by_email(db=db, email=token_data.email, error_if_not_found=False)
    if not user or not user.is_active:
        raise NotAuthenticated
    return user_schemas.UserDetail.model_validate(user)


CurrentUser = Annotated[user_schemas.UserDetail, Depends(get_current_user)]


async def get_admin(current_user: CurrentUser) -> user_schemas.UserDetail:
    """Ensure the current user is an admin."""
    if not current_user.is_admin:
        raise NotAuthorized
    return current_user
