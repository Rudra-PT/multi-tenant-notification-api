from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from src.database import engine, get_db
from src import models, schemas
from src.dependencies import verify_tenant_access

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Multi-Tenant Notification API")


@app.get("/")
async def root():
    return {"status": "System Online"}


@app.get("/api/notifications", response_model=list[schemas.NotificationResponse])
async def get_notifications(
    db: Session = Depends(get_db),
    user_context: dict = Depends(verify_tenant_access)
):
    secure_tenant_id = user_context["tenant_id"]
    notifications = db.query(models.Notification).filter(
        models.Notification.tenantId == secure_tenant_id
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
