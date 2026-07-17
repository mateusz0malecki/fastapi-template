from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from db.session import Base
from utils.models import TimestampsWithUUID


class UserModel(Base, TimestampsWithUUID):
    __tablename__ = "user"
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password: Mapped[str] = mapped_column(String)
    is_admin: Mapped[bool] = mapped_column(default=False)
    is_active: Mapped[bool] = mapped_column(default=True)
