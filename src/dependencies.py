from fastapi import Header, HTTPException


async def verify_tenant_access(
        x_tenant_id: str | None = Header(default=None),
        x_user_id: str | None = Header(default=None)
):
    if x_tenant_id is None:
        raise HTTPException(
            status_code=400,
            detail="Missing X-Tenant-Id header"
        )
    return {
        "tenant_id": x_tenant_id,
        "user_id": x_user_id
    }
