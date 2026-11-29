from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base

if TYPE_CHECKING:
    from app.db.models.node import Node
    from app.db.models.user import User


class NodeUserUsage(Base):
    __tablename__ = "node_user_usages"
    __table_args__ = (UniqueConstraint("created_at", "user_id", "node_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, unique=False, nullable=False)  # one hour per record
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"))
    node_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("nodes.id"))
    used_traffic: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)

    user: Mapped[User] = relationship("User", back_populates="node_usages")
    node: Mapped[Node] = relationship("Node", back_populates="user_usages")
