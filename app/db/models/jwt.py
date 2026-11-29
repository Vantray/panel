import os

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base


class JWT(Base):
    __tablename__ = "jwt"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    secret_key: Mapped[str] = mapped_column(String(64), nullable=False, default=lambda: os.urandom(32).hex())
