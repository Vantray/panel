from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.db.models.generics import IDMixin

if TYPE_CHECKING:
    from app.db.models.user import User


class NextPlan(Base, IDMixin):
    __tablename__ = "next_plans"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    data_limit: Mapped[int] = mapped_column(BigInteger, nullable=False)
    expire: Mapped[int | None] = mapped_column(Integer, nullable=True)
    add_remaining_traffic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")
    fire_on_either: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="0")

    user: Mapped[User] = relationship("User", back_populates="next_plan")
