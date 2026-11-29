import os
from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    Column,
    ColumnElement,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
    UniqueConstraint,
    func,
)
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql.expression import select, text

from app import xray
from app.db.base import Base
from app.models.node import NodeStatus
from app.models.proxy import (
    ProxyHostALPN,
    ProxyHostFingerprint,
    ProxyHostSecurity,
    ProxyTypes,
)
from app.models.user import ReminderType, UserDataLimitResetStrategy, UserStatus
from app.utils.helpers import utcnow


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(34), unique=True, index=True, nullable=True)
    hashed_password: Mapped[str] = mapped_column(String(128), nullable=True)
    users: Mapped[list[User]] = relationship("User", back_populates="admin")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)
    is_sudo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=True)
    password_reset_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    telegram_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, default=None)
    discord_webhook: Mapped[str | None] = mapped_column(String(1024), nullable=True, default=None)
    users_usage: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    usage_logs: Mapped[list[AdminUsageLogs]] = relationship("AdminUsageLogs", back_populates="admin")


class AdminUsageLogs(Base):
    __tablename__ = "admin_usage_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    admin_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("admins.id"))
    admin: Mapped[Admin] = relationship("Admin", back_populates="usage_logs")
    used_traffic_at_reset: Mapped[int] = mapped_column(BigInteger, nullable=False)
    reset_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(34, collation="NOCASE"), unique=True, index=True, nullable=True)
    proxies: Mapped[list[Proxy]] = relationship("Proxy", back_populates="user", cascade="all, delete-orphan")
    status: Mapped[UserStatus] = mapped_column(Enum(UserStatus), nullable=False, default=UserStatus.active)
    used_traffic: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    node_usages: Mapped[list[NodeUserUsage]] = relationship(
        "NodeUserUsage", back_populates="user", cascade="all, delete-orphan"
    )
    notification_reminders: Mapped[list[NotificationReminder]] = relationship(
        "NotificationReminder", back_populates="user", cascade="all, delete-orphan"
    )
    data_limit: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    data_limit_reset_strategy: Mapped[UserDataLimitResetStrategy] = mapped_column(
        Enum(UserDataLimitResetStrategy),
        nullable=False,
        default=UserDataLimitResetStrategy.no_reset,
    )
    usage_logs: Mapped[list[UserUsageResetLogs]] = relationship(
        "UserUsageResetLogs", back_populates="user"
    )  # maybe rename it to reset_usage_logs?
    expire: Mapped[int | None] = mapped_column(Integer, nullable=True)
    admin_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("admins.id"))
    admin: Mapped[Admin | None] = relationship("Admin", back_populates="users")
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


excluded_inbounds_association = Table(
    "exclude_inbounds_association",
    Base.metadata,
    Column("proxy_id", ForeignKey("proxies.id")),
    Column("inbound_tag", ForeignKey("inbounds.tag")),
)

template_inbounds_association = Table(
    "template_inbounds_association",
    Base.metadata,
    Column("user_template_id", ForeignKey("user_templates.id")),
    Column("inbound_tag", ForeignKey("inbounds.tag")),
)


class NextPlan(Base):
    __tablename__ = "next_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    data_limit: Mapped[int] = mapped_column(BigInteger, nullable=False)
    expire: Mapped[int | None] = mapped_column(Integer, nullable=True)
    add_remaining_traffic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")
    fire_on_either: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="0")

    user: Mapped[User] = relationship("User", back_populates="next_plan")


class UserTemplate(Base):
    __tablename__ = "user_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    data_limit: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    expire_duration: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)  # in seconds
    username_prefix: Mapped[str | None] = mapped_column(String(20), nullable=True)
    username_suffix: Mapped[str | None] = mapped_column(String(20), nullable=True)

    inbounds: Mapped[list[ProxyInbound]] = relationship("ProxyInbound", secondary=template_inbounds_association)


class UserUsageResetLogs(Base):
    __tablename__ = "user_usage_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"))
    user: Mapped[User] = relationship("User", back_populates="usage_logs")
    used_traffic_at_reset: Mapped[int] = mapped_column(BigInteger, nullable=False)
    reset_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)


class Proxy(Base):
    __tablename__ = "proxies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"))
    user: Mapped[User] = relationship("User", back_populates="proxies")
    type: Mapped[ProxyTypes] = mapped_column(Enum(ProxyTypes), nullable=False)
    settings: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    excluded_inbounds: Mapped[list[ProxyInbound]] = relationship(
        "ProxyInbound", secondary=excluded_inbounds_association
    )


class ProxyInbound(Base):
    __tablename__ = "inbounds"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tag: Mapped[str] = mapped_column(String(256), unique=True, nullable=False, index=True)
    hosts: Mapped[list[ProxyHost]] = relationship("ProxyHost", back_populates="inbound", cascade="all, delete-orphan")


class ProxyHost(Base):
    __tablename__ = "hosts"
    # __table_args__ = (
    #     UniqueConstraint('inbound_tag', 'remark'),
    # )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    remark: Mapped[str] = mapped_column(String(256), unique=False, nullable=False)
    address: Mapped[str] = mapped_column(String(256), unique=False, nullable=False)
    port: Mapped[int | None] = mapped_column(Integer, nullable=True)
    path: Mapped[str | None] = mapped_column(String(256), unique=False, nullable=True)
    sni: Mapped[str | None] = mapped_column(String(1000), unique=False, nullable=True)
    host: Mapped[str | None] = mapped_column(String(1000), unique=False, nullable=True)
    security: Mapped[ProxyHostSecurity] = mapped_column(
        Enum(ProxyHostSecurity),
        unique=False,
        nullable=False,
        default=ProxyHostSecurity.inbound_default,
    )
    alpn: Mapped[ProxyHostALPN] = mapped_column(
        Enum(ProxyHostALPN),
        unique=False,
        nullable=False,
        default=ProxyHostSecurity.none,
        server_default=ProxyHostSecurity.none.name,
    )
    fingerprint: Mapped[ProxyHostFingerprint] = mapped_column(
        Enum(ProxyHostFingerprint),
        unique=False,
        nullable=False,
        default=ProxyHostSecurity.none,
        server_default=ProxyHostSecurity.none.name,
    )

    inbound_tag: Mapped[str] = mapped_column(String(256), ForeignKey("inbounds.tag"), nullable=False)
    inbound: Mapped[ProxyInbound] = relationship("ProxyInbound", back_populates="hosts")
    allowinsecure: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_disabled: Mapped[bool | None] = mapped_column(Boolean, nullable=True, default=False)
    mux_enable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")
    fragment_setting: Mapped[str | None] = mapped_column(String(100), nullable=True)
    noise_setting: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    random_user_agent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")
    use_sni_as_host: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")


class System(Base):
    __tablename__ = "system"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    uplink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    downlink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)


class JWT(Base):
    __tablename__ = "jwt"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    secret_key: Mapped[str] = mapped_column(String(64), nullable=False, default=lambda: os.urandom(32).hex())


class TLS(Base):
    __tablename__ = "tls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    key: Mapped[str] = mapped_column(String(4096), nullable=False)
    certificate: Mapped[str] = mapped_column(String(2048), nullable=False)


class Node(Base):
    __tablename__ = "nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(256, collation="NOCASE"), unique=True, nullable=True)
    address: Mapped[str] = mapped_column(String(256), unique=False, nullable=False)
    port: Mapped[int] = mapped_column(Integer, unique=False, nullable=False)
    api_port: Mapped[int] = mapped_column(Integer, unique=False, nullable=False)
    xray_version: Mapped[str | None] = mapped_column(String(32), nullable=True)
    status: Mapped[NodeStatus] = mapped_column(Enum(NodeStatus), nullable=False, default=NodeStatus.connecting)
    last_status_change: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)
    message: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)
    uplink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    downlink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    user_usages: Mapped[list[NodeUserUsage]] = relationship(
        "NodeUserUsage", back_populates="node", cascade="all, delete-orphan"
    )
    usages: Mapped[list[NodeUsage]] = relationship("NodeUsage", back_populates="node", cascade="all, delete-orphan")
    usage_coefficient: Mapped[float] = mapped_column(Float, nullable=False, server_default=text("1.0"), default=1)


class NodeUserUsage(Base):
    __tablename__ = "node_user_usages"
    __table_args__ = (UniqueConstraint("created_at", "user_id", "node_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, unique=False, nullable=False)  # one hour per record
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"))
    user: Mapped[User] = relationship("User", back_populates="node_usages")
    node_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("nodes.id"))
    node: Mapped[Node] = relationship("Node", back_populates="user_usages")
    used_traffic: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)


class NodeUsage(Base):
    __tablename__ = "node_usages"
    __table_args__ = (UniqueConstraint("created_at", "node_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, unique=False, nullable=False)  # one hour per record
    node_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("nodes.id"))
    node: Mapped[Node] = relationship("Node", back_populates="usages")
    uplink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    downlink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)


class NotificationReminder(Base):
    __tablename__ = "notification_reminders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"))
    user: Mapped[User] = relationship("User", back_populates="notification_reminders")
    type: Mapped[ReminderType] = mapped_column(Enum(ReminderType), nullable=False)
    threshold: Mapped[int | None] = mapped_column(Integer, nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)
