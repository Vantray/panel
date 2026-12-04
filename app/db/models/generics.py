from typing import TypeVar

from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base


class IDMixin:
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )


M = TypeVar("M", bound=Base)
M_ID = TypeVar("M_ID", bound=IDMixin)
