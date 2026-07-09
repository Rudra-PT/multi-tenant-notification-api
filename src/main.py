from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from src.database import engine, get_db
from src import models, schemas
from src.dependencies import verify_tenant_access
from sqlalchemy import or_
from datetime import datetime, timezone

from src.seed import seed_database


models.Base.metadata.create_all(bind=engine)

seed_database()

app = FastAPI(title="Multi-Tenant Notification API")


@app.get("/")
async def root():
    return {"status": "System Online"}


@app.get("/app/notifications", response_model=list[schemas.NotificationResponse])
async def get_notifications(
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access)
):
    secure_tenant_id = user_context["tenant_id"]
    secure_user_id = user_context["user_id"]

    notifications = db.query(models.Notification).filter(

        models.Notification.tenantId == secure_tenant_id
    ).filter(
        or_(
            models.Notification.userId == secure_user_id,
            models.Notification.userId == None
        )
    ).all()

    return notifications


@app.post("/app/notifications", response_model=schemas.NotificationResponse)
async def create_notification(
    notification: schemas.NotificationCreate,
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access)
):
    secure_tenant_id = user_context["tenant_id"]
    new_notification = models.Notification(
        tenantId=secure_tenant_id,
        userId=notification.userId,
        type=notification.type,
        title=notification.title,
        body=notification.body
    )
    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    return new_notification


@app.get("/api/notifications/unread-count")
async def get_unread_count(
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access)
):
    secure_tenant_id = user_context["tenant_id"]
    secure_user_id = user_context["user_id"]

    count = db.query(models.Notification).filter(
        models.Notification.tenantId == secure_tenant_id,
        models.Notification.read == False
    ).filter(
        or_(
            models.Notification.userId == secure_user_id,
            models.Notification.userId == None
        )
    ).count()

    return {"count": count}


@app.patch("/api/notifications/read-all")
async def mark_all_read(
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access)
):
    secure_tenant_id = user_context["tenant_id"]
    secure_user_id = user_context["user_id"]

    unread_notifications = db.query(models.Notification).filter(
        models.Notification.tenantId == secure_tenant_id,
        models.Notification.read == False
    ).filter(
        or_(
            models.Notification.userId == secure_user_id,
            models.Notification.userId == None
        )
    ).all()

    now = datetime.now(timezone.utc)
    for notif in unread_notifications:
        notif.read = True
        notif.readAt = now

    db.commit()

    return {"message": f"Successfully marked {len(unread_notifications)} notifications as read."}
