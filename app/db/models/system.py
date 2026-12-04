from sqlalchemy import BigInteger
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base
from app.db.models.generics import IDMixin


class System(Base, IDMixin):
    __tablename__ = "system"

    uplink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    downlink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
