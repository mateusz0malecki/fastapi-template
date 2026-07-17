from pydantic import EmailStr

from utils.schemas import BaseConfig


class AccessToken(BaseConfig):
    token_type: str = "Bearer"
    access_token: str
    expires_in: int


class Token(AccessToken):
    pass


class TokenData(BaseConfig):
    email: EmailStr


class LoginRequest(BaseConfig):
    email: EmailStr
    password: str
