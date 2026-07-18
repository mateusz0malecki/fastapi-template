from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from schemas import auth_schemas
from settings import get_settings
from utils.exceptions import NotAuthenticated

app_settings = get_settings()

ALGORITHM = app_settings.jwt.algorithm
SECRET_KEY = app_settings.jwt.access_token_secret
EXPIRE_MINUTES = int(app_settings.jwt.access_token_expire_minutes)
REFRESH_SECRET_KEY = app_settings.jwt.refresh_token_secret
REFRESH_EXPIRE_MINUTES = int(app_settings.jwt.refresh_token_expire_minutes)


def create_token(data: dict, expires_delta=timedelta(minutes=EXPIRE_MINUTES), secret_key=SECRET_KEY) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(claims=to_encode, key=secret_key, algorithm=ALGORITHM)


def validate_token(token: str, secret_key=SECRET_KEY) -> auth_schemas.TokenData:
    try:
        payload = jwt.decode(token=token, key=secret_key, algorithms=[ALGORITHM])
    except JWTError:
        raise NotAuthenticated

    email: str = payload.get("sub")
    if not email:
        raise NotAuthenticated
    return auth_schemas.TokenData(email=email)


def create_refresh_token(
    data: dict,
    expires_delta=timedelta(minutes=REFRESH_EXPIRE_MINUTES),
    secret_key=REFRESH_SECRET_KEY,
) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(claims=to_encode, key=secret_key, algorithm=ALGORITHM)


def validate_refresh_token(token: str, secret_key=REFRESH_SECRET_KEY) -> auth_schemas.TokenData:
    try:
        payload = jwt.decode(token=token, key=secret_key, algorithms=[ALGORITHM])
    except JWTError:
        raise NotAuthenticated

    if payload.get("type") != "refresh":
        raise NotAuthenticated

    email: str = payload.get("sub")
    if not email:
        raise NotAuthenticated
    return auth_schemas.TokenData(email=email)


def refresh_access_token(refresh_token: str) -> auth_schemas.Token:
    token_data = validate_refresh_token(refresh_token)
    return auth_schemas.Token(
        access_token=create_token(data={"sub": token_data.email}),
        access_expires_in=EXPIRE_MINUTES * 60,
    )


def create_token_pair(email: str) -> auth_schemas.Token:
    return auth_schemas.Token(
        access_token=create_token(data={"sub": email}),
        access_expires_in=EXPIRE_MINUTES * 60,
        refresh_token=create_refresh_token(data={"sub": email}),
        refresh_expires_in=REFRESH_EXPIRE_MINUTES * 60,
    )
