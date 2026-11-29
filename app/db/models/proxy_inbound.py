from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base

if TYPE_CHECKING:
    from app.db.models.proxy_host import ProxyHost


class ProxyInbound(Base):
    __tablename__ = "inbounds"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tag: Mapped[str] = mapped_column(String(256), unique=True, nullable=False, index=True)

    hosts: Mapped[list[ProxyHost]] = relationship("ProxyHost", back_populates="inbound", cascade="all, delete-orphan")
