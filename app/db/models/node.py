from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, Enum, Float, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.models.node import NodeStatus
from app.utils.helpers import utcnow

if TYPE_CHECKING:
    from app.db.models.node_usage import NodeUsage
    from app.db.models.node_user_usage import NodeUserUsage


class Node(Base):
    __tablename__ = "nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(256, collation="NOCASE"), unique=True, nullable=True)
    address: Mapped[str] = mapped_column(String(256), unique=False, nullable=False)
    port: Mapped[int] = mapped_column(Integer, unique=False, nullable=False)
    api_port: Mapped[int] = mapped_column(Integer, unique=False, nullable=False)
    xray_version: Mapped[str | None] = mapped_column(String(32), nullable=True)
    status: Mapped[NodeStatus] = mapped_column(Enum(NodeStatus), nullable=False, default=NodeStatus.connecting)
    usage_coefficient: Mapped[float] = mapped_column(Float, nullable=False, server_default=text("1.0"), default=1)
    last_status_change: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)
    message: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=True)
    uplink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    downlink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)

    user_usages: Mapped[list[NodeUserUsage]] = relationship(
        "NodeUserUsage", back_populates="node", cascade="all, delete-orphan"
    )
    usages: Mapped[list[NodeUsage]] = relationship("NodeUsage", back_populates="node", cascade="all, delete-orphan")
