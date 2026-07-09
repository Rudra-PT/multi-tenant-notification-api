from pydantic import BaseModel
from datetime import datetime


class NotificationCreate(BaseModel):
    userId: str | None = None
    type: str
    title: str
    body: str


class NotificationResponse(BaseModel):
    id: str
    tenantId: str
    userId: str | None
    type: str
    title: str
    body: str
    read: bool
    createdAt: datetime
    readAt: datetime | None


class config:
    from_attributes = True
