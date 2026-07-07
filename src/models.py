from sqlalchemy import Column, String, Boolean, DateTime
from src.database import Base
from datetime import datetime, timezone
import uuid


def generate_uuid():
    return str(uuid.uuid4())


class Notification(Base):
    __tablename__ = "Notifications"

    id = Column(String, primary_key=True, default=generate_uuid)
    tenantId = Column(String, nullable=False, index=True)
    userId = Column(String, nullable=True, index=True)
    type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    body = Column(String, nullable=False)
    read = Column(Boolean, default=False)
    createdAt = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    readAt = Column(DateTime, nullable=True)
