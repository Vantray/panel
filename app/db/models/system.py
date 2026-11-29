from sqlalchemy import BigInteger, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base


class System(Base):
    __tablename__ = "system"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    uplink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
    downlink: Mapped[int] = mapped_column(BigInteger, default=0, nullable=True)
