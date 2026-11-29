from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Column, Enum, ForeignKey, Integer, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.models.proxy import ProxyTypes

if TYPE_CHECKING:
    from app.db.models.proxy_inbound import ProxyInbound
    from app.db.models.user import User


excluded_inbounds_association = Table(
    "exclude_inbounds_association",
    Base.metadata,
    Column("proxy_id", ForeignKey("proxies.id")),
    Column("inbound_tag", ForeignKey("inbounds.tag")),
)


class Proxy(Base):
    __tablename__ = "proxies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"))
    type: Mapped[ProxyTypes] = mapped_column(Enum(ProxyTypes), nullable=False)
    settings: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)

    user: Mapped[User] = relationship("User", back_populates="proxies")
    excluded_inbounds: Mapped[list[ProxyInbound]] = relationship(
        "ProxyInbound", secondary=excluded_inbounds_association
    )
