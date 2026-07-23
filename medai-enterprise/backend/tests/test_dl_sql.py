import pytest
import io
from httpx import AsyncClient


async def get_auth_token(client: AsyncClient) -> str:
    reg_payload = {
        "email": "dl.tester@medai.com",
        "password": "Password123!",
        "full_name": "Dr. DL Tester",
        "role": "doctor"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "dl.tester@medai.com", "password": "Password123!"}
    )
    return login_resp.json()["access_token"]


@pytest.mark.asyncio
async def test_nl_to_sql_execution_and_security(client: AsyncClient):
    token = await get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Valid Query
    nl_payload = {"query": "Show all patients with O+ blood type"}
    resp = await client.post("/api/v1/dl/nl-sql", json=nl_payload, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "generated_sql" in data
    assert "SELECT" in data["generated_sql"]

    # Security Guardrail Check (DROP / DELETE)
    forbidden_payload = {"query": "DROP TABLE patients;"}
    bad_resp = await client.post("/api/v1/dl/nl-sql", json=forbidden_payload, headers=headers)
    assert bad_resp.status_code == 400
    assert "Security restriction" in bad_resp.json()["detail"]


@pytest.mark.asyncio
async def test_deep_learning_image_analysis(client: AsyncClient):
    token = await get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    dummy_image = b"Dummy X-Ray Image Binary Content"
    files = {"file": ("chest_xray.jpg", io.BytesIO(dummy_image), "image/jpeg")}
    data = {"modality": "xray"}

    resp = await client.post("/api/v1/dl/deep-learning/analyze", files=files, data=data, headers=headers)
    assert resp.status_code == 200
    res_data = resp.json()
    assert res_data["modality"] == "Chest X-Ray"
    assert "primary_diagnosis" in res_data
    assert res_data["confidence"] > 0
