from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from auth.jwt import create_token_pair, refresh_access_token
from auth.validate_user import authenticate_user
from db.models import UserModel
from db.session import get_db
from routers import _401
from schemas import auth_schemas, user_schemas
from settings import get_settings
from utils.exceptions import EntityConflict

env = get_settings()
router = APIRouter(prefix=env.root_path, tags=["Auth"])

DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.post(
    "/login",
    response_model=auth_schemas.Token,
    summary="Log in with email and password",
    responses={200: {"description": "Authentication succeeded."}, **_401},
)
async def login(
    db: DbSession,
    body: auth_schemas.LoginRequest,
):
    """
    Authenticate with email and password to obtain a JWT access token.

    ### Request body
    | Field | Type | Required | Description |
    |---|---|---|---|
    | `email` | string | yes | Account email |
    | `password` | string | yes | Account password |
    """
    user = await authenticate_user(body, db)
    return create_token_pair(email=user.email)


@router.post(
    "/refresh",
    response_model=auth_schemas.AccessToken,
    summary="Exchange a refresh token for a new access token",
    responses={200: {"description": "A new access token was issued."}, **_401},
)
async def refresh(body: auth_schemas.RefreshRequest):
    """
    Exchange a valid refresh token for a new access token.

    ### Request body
    | Field | Type | Required | Description |
    |---|---|---|---|
    | `refresh_token` | string | yes | A valid refresh token |
    """
    return refresh_access_token(body.refresh_token)


@router.post(
    "/register",
    response_model=user_schemas.UserDetail,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    responses={
        201: {"description": "User created successfully."},
        400: {"description": "A user with the given email already exists."},
    },
)
async def register(
    db: DbSession,
    request: user_schemas.UserCreate,
):
    """
    Create a new user account.

    ### Request body
    | Field | Type | Required | Constraints |
    |---|---|---|---|
    | `email` | string | yes | unique, valid email format |
    | `password` | string | yes | min 8 chars, at least 1 letter and 1 digit |
    | `repeat_password` | string | yes | must match `password` |
    """
    created_user = UserModel(email=request.email, password=request.password)
    try:
        db.add(created_user)
        await db.commit()
        await db.refresh(created_user)
        return created_user
    except IntegrityError:
        await db.rollback()
        raise EntityConflict(f"User with email '{request.email}' already exists.")
