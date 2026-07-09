from src.database import SessionLocal
from src.models import Notification
from datetime import datetime


def seed_database():
    db = SessionLocal()

    try:
        if db.query(Notification).first():
            print("Database already seeded. Skipping injection.")
            return

        print("Empty database detected. Injecting challenge seed data...")

        seed_records = [
            Notification(
                id="n1", tenantId="t1", userId=None, type="member_invited",
                title="New team member", body="Sarah joined Nova Talent",
                read=False, createdAt=datetime.strptime("2026-07-01T09:00:00Z", "%Y-%m-%dT%H:%M:%SZ"), readAt=None
            ),
            Notification(
                id="n2", tenantId="t1", userId="u1", type="new_reply",
                title="Creator replied", body="Priya Sharma replied to your outreach message",
                read=False, createdAt=datetime.strptime("2026-07-02T14:30:00Z", "%Y-%m-%dT%H:%M:%SZ"), readAt=None
            ),
            Notification(
                id="n3", tenantId="t1", userId="u1", type="report_ready",
                title="Report ready", body="Your July campaign report is ready to view",
                read=True, createdAt=datetime.strptime("2026-06-28T08:00:00Z", "%Y-%m-%dT%H:%M:%SZ"),
                readAt=datetime.strptime(
                    "2026-06-28T10:00:00Z", "%Y-%m-%dT%H:%M:%SZ")
            ),
            Notification(
                id="n4", tenantId="t2", userId=None, type="member_invited",
                title="New team member", body="James joined Bright Star Agency",
                read=False, createdAt=datetime.strptime("2026-07-01T09:05:00Z", "%Y-%m-%dT%H:%M:%SZ"), readAt=None
            )
        ]

        db.add_all(seed_records)
        db.commit()
        print("Seed data successfully injected!")

    finally:
        db.close()
