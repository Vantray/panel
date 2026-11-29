from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base
from app.models.proxy import (
    ProxyHostALPN,
    ProxyHostFingerprint,
    ProxyHostSecurity,
)

if TYPE_CHECKING:
    from app.db.models.proxy_inbound import ProxyInbound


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
    allowinsecure: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_disabled: Mapped[bool | None] = mapped_column(Boolean, nullable=True, default=False)
    mux_enable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")
    fragment_setting: Mapped[str | None] = mapped_column(String(100), nullable=True)
    noise_setting: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    random_user_agent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")
    use_sni_as_host: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")

    inbound: Mapped[ProxyInbound] = relationship("ProxyInbound", back_populates="hosts")
