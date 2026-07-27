from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_
from sqlalchemy.orm import Session

from src import models, schemas
from src.database import engine, get_db
from src.dependencies import verify_tenant_access
from src.seed import seed_database


# Use lifespan for app startup logic instead of top-level script execution
@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    seed_database()
    yield


app = FastAPI(title="Multi-Tenant Notification API", lifespan=lifespan)

# Restrict origins when credentials are enabled
origins = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://multi-tenant-notification-api.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"status": "System Online"}


@app.get("/app/notifications", response_model=list[schemas.NotificationResponse])
async def get_app_notifications(
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access),
):
    secure_tenant_id = user_context["tenant_id"]
    secure_user_id = user_context["user_id"]

    return (
        db.query(models.Notification)
        .filter(models.Notification.tenantId == secure_tenant_id)
        .filter(
            or_(
                models.Notification.userId == secure_user_id,
                models.Notification.userId.is_(None),
            )
        )
        .all()
    )


@app.post("/app/notifications", response_model=schemas.NotificationResponse)
async def create_notification(
    notification: schemas.NotificationCreate,
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access),
):
    secure_tenant_id = user_context["tenant_id"]
    new_notification = models.Notification(
        tenantId=secure_tenant_id,
        userId=notification.userId,
        type=notification.type,
        title=notification.title,
        body=notification.body,
    )
    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    return new_notification


@app.get("/api/notifications/unread-count")
async def get_unread_count(
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access),
):
    secure_tenant_id = user_context["tenant_id"]
    secure_user_id = user_context["user_id"]

    count = (
        db.query(models.Notification)
        .filter(
            models.Notification.tenantId == secure_tenant_id,
            models.Notification.read == False,
        )
        .filter(
            or_(
                models.Notification.userId == secure_user_id,
                models.Notification.userId.is_(None),
            )
        )
        .count()
    )

    return {"count": count}


@app.patch("/api/notifications/read-all")
async def mark_all_read(
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access),
):
    secure_tenant_id = user_context["tenant_id"]
    secure_user_id = user_context["user_id"]
    now = datetime.now(timezone.utc)

    # Perform a single bulk SQL update instead of a slow loop
    updated_count = (
        db.query(models.Notification)
        .filter(
            models.Notification.tenantId == secure_tenant_id,
            models.Notification.read == False,
        )
        .filter(
            or_(
                models.Notification.userId == secure_user_id,
                models.Notification.userId.is_(None),
            )
        )
        .update(
            {models.Notification.read: True, models.Notification.readAt: now},
            synchronize_session=False,
        )
    )

    db.commit()

    return {"message": f"Successfully marked {updated_count} notifications as read."}


@app.patch(
    "/api/notifications/{notification_id}/read",
    response_model=schemas.NotificationResponse,
)
async def mark_single_read(
    notification_id: str,
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access),
):
    secure_tenant_id = user_context["tenant_id"]
    secure_user_id = user_context["user_id"]

    notification = (
        db.query(models.Notification)
        .filter(
            models.Notification.id == notification_id,
            models.Notification.tenantId == secure_tenant_id,
        )
        .filter(
            or_(
                models.Notification.userId == secure_user_id,
                models.Notification.userId.is_(None),
            )
        )
        .first()
    )

    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    notification.read = True
    notification.readAt = datetime.now(timezone.utc)

    db.commit()
    db.refresh(notification)

    return notification


@app.get("/api/notifications", response_model=list[schemas.NotificationResponse])
async def get_notifications(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access),
):
    secure_tenant_id = user_context["tenant_id"]
    secure_user_id = user_context["user_id"]

    return (
        db.query(models.Notification)
        .filter(models.Notification.tenantId == secure_tenant_id)
        .filter(
            or_(
                models.Notification.userId == secure_user_id,
                models.Notification.userId.is_(None),
            )
        )
        .order_by(
            models.Notification.read.asc(),
            models.Notification.createdAt.desc(),
        )
        .offset(offset)
        .limit(limit)
        .all()
    )
