from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.utils.helpers import utcnow

if TYPE_CHECKING:
    from app.db.models.admin_usage_logs import AdminUsageLogs
    from app.db.models.user import User


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(34), unique=True, index=True, nullable=True)
    hashed_password: Mapped[str] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)
    is_sudo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=True)
    password_reset_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    telegram_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, default=None)
    discord_webhook: Mapped[str | None] = mapped_column(String(1024), nullable=True, default=None)
    users_usage: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    users: Mapped[list[User]] = relationship("User", back_populates="admin")
    usage_logs: Mapped[list[AdminUsageLogs]] = relationship("AdminUsageLogs", back_populates="admin")
