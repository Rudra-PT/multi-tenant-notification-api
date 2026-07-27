import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column
from src.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class Notification(Base):
    __tablename__ = "Notifications"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=generate_uuid)
    tenantId: Mapped[str] = mapped_column(String, nullable=False, index=True)
    userId: Mapped[Optional[str]] = mapped_column(
        String, nullable=True, index=True)
    type: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    body: Mapped[str] = mapped_column(String, nullable=False)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    createdAt: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    readAt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
