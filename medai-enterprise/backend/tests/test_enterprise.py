import pytest
from httpx import AsyncClient


async def get_admin_token(client: AsyncClient) -> str:
    reg_payload = {
        "email": "admin.ent@medai.com",
        "password": "AdminPassword123!",
        "full_name": "System Administrator",
        "role": "admin"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "admin.ent@medai.com", "password": "AdminPassword123!"}
    )
    return login_resp.json()["access_token"]


@pytest.mark.asyncio
async def test_pdf_export_and_audit_logs(client: AsyncClient):
    token = await get_admin_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Export PDF HTML report
    pdf_resp = await client.get("/api/v1/enterprise/export-pdf/1", headers=headers)
    assert pdf_resp.status_code == 200
    assert "MedAI Enterprise" in pdf_resp.text

    # 2. Fetch HIPAA audit logs
    audit_resp = await client.get("/api/v1/enterprise/audit-logs", headers=headers)
    assert audit_resp.status_code == 200
    logs = audit_resp.json()
    assert isinstance(logs, list)
    assert len(logs) >= 1
