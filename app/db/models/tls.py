from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base


class TLS(Base):
    __tablename__ = "tls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    key: Mapped[str] = mapped_column(String(4096), nullable=False)
    certificate: Mapped[str] = mapped_column(String(2048), nullable=False)
