import re
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import EmailStr, Field, model_validator

from auth.hash import Hash
from utils.schemas import BaseConfig, CustomPagination

PASSWORD_PATTERN = r"^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{8,}$"


class UserPaginationParams(BaseConfig):
    page: int = Field(default=1, gt=0, description="Page number (1-based).")
    page_size: int = Field(default=25, gt=0, le=1000, description="Number of users per page (max 1000).")
    sort: Literal["created_at", "-created_at", "email", "-email"] = Field(
        default="-created_at", description="Sort field and direction. Prefix with '-' for descending."
    )


class UserBase(BaseConfig):
    id: UUID
    email: EmailStr
    is_admin: bool
    is_active: bool


class UserDetail(UserBase):
    updated_at: datetime | None = None
    created_at: datetime | None = None


class UserPasswords(BaseConfig):
    password: str = Field(examples=["string123"])
    repeat_password: str = Field(examples=["string123"])

    @model_validator(mode="after")
    def validate_password(self):
        if self.password != self.repeat_password:
            raise ValueError("Two given passwords do not match.")

        pattern = re.compile(PASSWORD_PATTERN)
        if not pattern.match(self.password):
            raise ValueError(
                "Password has to be at least 8 characters long and contain at least 1 letter and 1 number."
            )
        self.password = Hash.get_password_hash(self.password)
        return self


class UserCreate(UserPasswords):
    email: EmailStr


class UserEdit(BaseConfig):
    email: EmailStr | None = None
    password: str | None = None
    repeat_password: str | None = None

    @model_validator(mode="after")
    def validate_password(self):
        if self.password is None and self.repeat_password is None:
            return self
        if self.password != self.repeat_password:
            raise ValueError("Two given passwords do not match.")

        pattern = re.compile(PASSWORD_PATTERN)
        if not self.password or not pattern.match(self.password):
            raise ValueError(
                "Password has to be at least 8 characters long and contain at least 1 letter and 1 number."
            )
        self.password = Hash.get_password_hash(self.password)
        return self


class UserPagination(CustomPagination):
    records: list[UserBase] = []
