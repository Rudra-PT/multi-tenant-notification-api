import httpx
import time

API_URL = "http://127.0.0.1:8000/api/notifications"


def fire_event(tenant_id: str, user_id: str | None, payload: dict):
    headers = {"X-Tenant-Id": tenant_id}
    if user_id:
        headers["X-User-Id"] = user_id

    try:
        response = httpx.post(API_URL, headers=headers, json=payload)
        if response.status_code == 200:
            print(f"✅ Success! Created: {payload['title']}")
        else:
            print(f"⚠️ Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")


if __name__ == "__main__":
    print("=== Starting Notification Simulation ===")

    fire_event("t1", None, {
        "userId": None,
        "type": "member_invited",
        "title": "Welcome Aboard!",
        "body": "Alex joined the Nova Talent workspace."
    })

    time.sleep(1)

    fire_event("t1", "u1", {
        "userId": "u1",
        "type": "new_reply",
        "title": "VIP Client Replied",
        "body": "Mr. Stark replied to your outreach message."
    })

    print("=== Simulation Complete ===")
