from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base

if TYPE_CHECKING:
    from app.db.models.node import Node


class NodeUsage(Base):
    __tablename__ = "node_usages"
    __table_args__ = (UniqueConstraint("created_at", "node_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, unique=False, nullable=False)  # one hour per record
    node_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("nodes.id"))
    uplink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    downlink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)

    node: Mapped[Node] = relationship("Node", back_populates="usages")
