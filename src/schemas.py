from datetime import datetime
from pydantic import BaseModel, ConfigDict


class NotificationCreate(BaseModel):
    userId: str | None = None
    type: str
    title: str
    body: str


class NotificationResponse(BaseModel):
    # Enable ORM mode for Pydantic v2 inside the schema class
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenantId: str
    userId: str | None
    type: str
    title: str
    body: str
    read: bool
    createdAt: datetime
    readAt: datetime | None
