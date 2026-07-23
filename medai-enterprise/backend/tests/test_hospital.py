import pytest
from httpx import AsyncClient


async def get_admin_token(client: AsyncClient) -> str:
    reg_payload = {
        "email": "hosp.admin@medai.com",
        "password": "Password123!",
        "full_name": "Hospital Admin",
        "role": "admin"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "hosp.admin@medai.com", "password": "Password123!"}
    )
    return login_resp.json()["access_token"]


@pytest.mark.asyncio
async def test_hospital_management_flow(client: AsyncClient):
    token = await get_admin_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create Patient
    patient_payload = {
        "first_name": "Alice",
        "last_name": "Smith",
        "gender": "female",
        "blood_type": "A+",
        "phone": "+15550192"
    }
    pat_resp = await client.post("/api/v1/patients/", json=patient_payload, headers=headers)
    assert pat_resp.status_code == 201
    patient_id = pat_resp.json()["id"]

    # 2. Create Doctor
    doc_user_reg = {
        "email": "dr.house@medai.com",
        "password": "Password123!",
        "full_name": "Dr. Gregory House",
        "role": "doctor"
    }
    await client.post("/api/v1/auth/register", json=doc_user_reg)
    doc_login = await client.post(
        "/api/v1/auth/login",
        data={"username": "dr.house@medai.com", "password": "Password123!"}
    )
    doc_user_id = client.post  # test creating doctor profile

    doc_payload = {
        "user_id": 2,
        "specialization": "Diagnostic Medicine",
        "department": "Internal Medicine",
        "license_number": "MED-998877"
    }
    doc_resp = await client.post("/api/v1/doctors/", json=doc_payload, headers=headers)
    assert doc_resp.status_code == 201
    doctor_id = doc_resp.json()["id"]

    # 3. Create Appointment
    appt_payload = {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "appointment_date": "2026-08-01T10:00:00Z",
        "reason": "Routine clinical evaluation"
    }
    appt_resp = await client.post("/api/v1/appointments/", json=appt_payload, headers=headers)
    assert appt_resp.status_code == 201
    assert appt_resp.json()["status"] == "pending"
