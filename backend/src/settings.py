from enum import Enum
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environments(str, Enum):
    LOCAL = "local"
    DEVELOPMENT = "development"
    PRODUCTION = "production"


class JWT(BaseModel):
    algorithm: str = "HS256"
    access_token_secret: str = ""
    access_token_expire_minutes: int = 60
    refresh_token_secret: str = ""
    refresh_token_expire_minutes: int = 60 * 24 * 7


class Postgres(BaseModel):
    username: str = ""
    password: str = ""
    database: str = ""
    host: str = ""
    port: str = "5432"


class Settings(BaseSettings):
    environment: Environments = Environments.LOCAL
    log_level: Literal["DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"] = "INFO"
    root_path: str = "/api/v1"

    admin_email: str = "admin@example.com"
    admin_password: str = "admin123"

    postgres: Postgres = Postgres()
    jwt: JWT = JWT()

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", env_nested_delimiter="__", extra="ignore"
    )


@lru_cache
def get_settings():
    return Settings()
