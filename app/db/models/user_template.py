from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base

if TYPE_CHECKING:
    from app.db.models.proxy_inbound import ProxyInbound

template_inbounds_association = Table(
    "template_inbounds_association",
    Base.metadata,
    Column("user_template_id", ForeignKey("user_templates.id")),
    Column("inbound_tag", ForeignKey("inbounds.tag")),
)


class UserTemplate(Base):
    __tablename__ = "user_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    data_limit: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    expire_duration: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)  # in seconds
    username_prefix: Mapped[str | None] = mapped_column(String(20), nullable=True)
    username_suffix: Mapped[str | None] = mapped_column(String(20), nullable=True)

    inbounds: Mapped[list[ProxyInbound]] = relationship("ProxyInbound", secondary=template_inbounds_association)
