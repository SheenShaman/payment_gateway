from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Merchant(Base):
    __tablename__ = "merchants"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    api_token: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    api_secret: Mapped[str] = mapped_column(String, nullable=False)
