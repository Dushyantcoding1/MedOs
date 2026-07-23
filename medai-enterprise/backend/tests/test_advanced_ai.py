import pytest
import io
from httpx import AsyncClient


async def get_auth_token(client: AsyncClient) -> str:
    reg_payload = {
        "email": "adv.tester@medai.com",
        "password": "Password123!",
        "full_name": "Dr. Advanced Tester",
        "role": "doctor"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "adv.tester@medai.com", "password": "Password123!"}
    )
    return login_resp.json()["access_token"]


@pytest.mark.asyncio
async def test_prescription_ocr_extraction(client: AsyncClient):
    token = await get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    dummy_file = b"Prescription Text Data Image Bytes"
    files = {"file": ("rx_sample.jpg", io.BytesIO(dummy_file), "image/jpeg")}

    resp = await client.post("/api/v1/ai/ocr/prescription", files=files, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "medications" in data
    assert len(data["medications"]) >= 1
    assert "drug_interaction_alerts" in data


@pytest.mark.asyncio
async def test_multi_agent_consultation(client: AsyncClient):
    token = await get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    consult_payload = {
        "chief_complaint": "High fever, dyspnea, and productive cough",
        "clinical_notes": "Patient presents with chills and right-sided pleuritic chest pain.",
        "imaging_findings": "Right lower lobe lobar consolidation."
    }

    resp = await client.post("/api/v1/ai/agents/consult", json=consult_payload, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "supervisor_synthesis" in data
    assert len(data["agent_reports"]) == 4
    assert data["consensus_confidence"] > 0


@pytest.mark.asyncio
async def test_hospital_analytics_dashboard(client: AsyncClient):
    token = await get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    resp = await client.get("/api/v1/ai/analytics/dashboard", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "bed_occupancy_rate" in data
    assert "readmission_risk_alerts" in data
    assert "disease_trends" in data
