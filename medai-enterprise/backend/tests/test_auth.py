import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@pytest.mark.asyncio
async def test_register_and_login_flow(client: AsyncClient):
    # 1. Register User
    reg_payload = {
        "email": "doctor.smith@medai.com",
        "password": "SecurePassword123!",
        "full_name": "Dr. John Smith",
        "role": "doctor"
    }
    reg_resp = await client.post("/api/v1/auth/register", json=reg_payload)
    assert reg_resp.status_code == 201
    data = reg_resp.json()
    assert data["email"] == "doctor.smith@medai.com"
    assert data["role"] == "doctor"

    # 2. Login User
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "doctor.smith@medai.com", "password": "SecurePassword123!"}
    )
    assert login_resp.status_code == 200
    tokens = login_resp.json()
    assert "access_token" in tokens
    assert tokens["token_type"] == "bearer"

    # 3. Get /me Profile
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    me_resp = await client.get("/api/v1/auth/me", headers=headers)
    assert me_resp.status_code == 200
    profile = me_resp.json()
    assert profile["email"] == "doctor.smith@medai.com"
    assert profile["role"] == "doctor"
