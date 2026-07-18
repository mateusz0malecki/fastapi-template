from pydantic import EmailStr

from utils.schemas import BaseConfig


class AccessToken(BaseConfig):
    token_type: str = "Bearer"
    access_token: str
    access_expires_in: int


class Token(AccessToken):
    refresh_token: str | None = None
    refresh_expires_in: int | None = None


class TokenData(BaseConfig):
    email: EmailStr


class LoginRequest(BaseConfig):
    email: EmailStr
    password: str


class RefreshRequest(BaseConfig):
    refresh_token: str
