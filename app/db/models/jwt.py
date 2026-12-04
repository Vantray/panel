import os

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base
from app.db.models.generics import IDMixin


class JWT(Base, IDMixin):
    __tablename__ = "jwt"

    secret_key: Mapped[str] = mapped_column(String(64), nullable=False, default=lambda: os.urandom(32).hex())
