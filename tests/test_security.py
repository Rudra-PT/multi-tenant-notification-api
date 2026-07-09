from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_tenant_isolation_on_get():
    response = client.get(
        "/api/notifications",
        headers={"x-tenant-id": "t1", "x-user-id": "u1"}
    )

    assert response.status_code == 200
    data = response.json()

    for notif in data:
        assert notif["tenantId"] == "t1"


def test_hacker_cannot_read_other_tenant_notification():
    response = client.patch(
        "/api/notifications/n4/read",
        headers={"x-tenant-id": "t1", "x-user-id": "u1"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Notification not found"
