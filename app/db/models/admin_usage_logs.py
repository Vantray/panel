from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.utils.helpers import utcnow

if TYPE_CHECKING:
    from app.db.models.admin import Admin


class AdminUsageLogs(Base):
    __tablename__ = "admin_usage_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    admin_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("admins.id"))
    used_traffic_at_reset: Mapped[int] = mapped_column(BigInteger, nullable=False)
    reset_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)

    admin: Mapped[Admin] = relationship("Admin", back_populates="usage_logs")
