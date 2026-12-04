from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, ColumnElement, DateTime, Enum, ForeignKey, Integer, String, func, select
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.db.models.user_usage_reset_logs import UserUsageResetLogs
from app.integrations import xray
from app.models.proxy import ProxyTypes
from app.models.user import UserDataLimitResetStrategy, UserStatus
from app.utils.helpers import utcnow

if TYPE_CHECKING:
    from app.db.models.admin import Admin
    from app.db.models.next_plan import NextPlan
    from app.db.models.node_user_usage import NodeUserUsage
    from app.db.models.notification_reminder import NotificationReminder
    from app.db.models.proxy import Proxy


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(34, collation="NOCASE"), unique=True, index=True, nullable=True)
    status: Mapped[UserStatus] = mapped_column(Enum(UserStatus), nullable=False, default=UserStatus.active)
    used_traffic: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    data_limit: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    data_limit_reset_strategy: Mapped[UserDataLimitResetStrategy] = mapped_column(
        Enum(UserDataLimitResetStrategy),
        nullable=False,
        default=UserDataLimitResetStrategy.no_reset,
    )
    expire: Mapped[int | None] = mapped_column(Integer, nullable=True)
    admin_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("admins.id"))
    sub_revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, default=None)
    sub_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, default=None)
    sub_last_user_agent: Mapped[str | None] = mapped_column(String(512), nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True, default=None)
    online_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, default=None)
    on_hold_expire_duration: Mapped[int | None] = mapped_column(BigInteger, nullable=True, default=None)
    on_hold_timeout: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, default=None)

    # * Positive values: User will be deleted after the value of this field in days automatically.
    # * Negative values: User won't be deleted automatically at all.
    # * NULL: Uses global settings.
    auto_delete_in_days: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)

    edit_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, default=None)
    last_status_change: Mapped[datetime | None] = mapped_column(DateTime, default=utcnow, nullable=True)

    next_plan: Mapped[NextPlan | None] = relationship(
        "NextPlan", uselist=False, back_populates="user", cascade="all, delete-orphan"
    )
    proxies: Mapped[list[Proxy]] = relationship("Proxy", back_populates="user", cascade="all, delete-orphan")
    node_usages: Mapped[list[NodeUserUsage]] = relationship(
        "NodeUserUsage", back_populates="user", cascade="all, delete-orphan"
    )
    notification_reminders: Mapped[list[NotificationReminder]] = relationship(
        "NotificationReminder", back_populates="user", cascade="all, delete-orphan"
    )
    usage_logs: Mapped[list[UserUsageResetLogs]] = relationship("UserUsageResetLogs", back_populates="user")
    admin: Mapped[Admin | None] = relationship("Admin", back_populates="users")

    @hybrid_property
    def reseted_usage(self) -> int:
        return int(sum([log.used_traffic_at_reset for log in self.usage_logs]))

    @reseted_usage.expression  # type: ignore[no-redef]
    def reseted_usage(cls) -> ColumnElement[int]:
        return (
            select(func.sum(UserUsageResetLogs.used_traffic_at_reset))
            .where(UserUsageResetLogs.user_id == cls.id)
            .label("reseted_usage")
        )

    @property
    def lifetime_used_traffic(self) -> int:
        return int(sum([log.used_traffic_at_reset for log in self.usage_logs]) + self.used_traffic)

    @property
    def last_traffic_reset_time(self) -> datetime:
        return self.usage_logs[-1].reset_at if self.usage_logs else self.created_at

    @property
    def excluded_inbounds(self) -> dict[ProxyTypes, list[str]]:
        _ = {}
        for proxy in self.proxies:
            _[proxy.type] = [i.tag for i in proxy.excluded_inbounds]
        return _

    @property
    def inbounds(self) -> dict[ProxyTypes, list[str]]:
        _ = {}
        for proxy in self.proxies:
            _[proxy.type] = []
            excluded_tags = [i.tag for i in proxy.excluded_inbounds]
            for inbound in xray.config.inbounds_by_protocol.get(proxy.type, []):
                if inbound["tag"] not in excluded_tags:
                    _[proxy.type].append(inbound["tag"])

        return _
