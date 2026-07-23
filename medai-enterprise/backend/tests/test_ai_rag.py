import pytest
from httpx import AsyncClient


async def get_auth_token(client: AsyncClient) -> str:
    reg_payload = {
        "email": "ai.tester@medai.com",
        "password": "Password123!",
        "full_name": "Dr. AI Tester",
        "role": "doctor"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "ai.tester@medai.com", "password": "Password123!"}
    )
    return login_resp.json()["access_token"]


@pytest.mark.asyncio
async def test_medical_chat_assistant(client: AsyncClient):
    token = await get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    chat_payload = {
        "messages": [
            {"role": "user", "content": "What are the first-line treatments for bacterial pneumonia?"}
        ]
    }

    resp = await client.post("/api/v1/ai/chat", json=chat_payload, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "response" in data
    assert len(data["response"]) > 0


@pytest.mark.asyncio
async def test_rag_ingest_and_query(client: AsyncClient):
    token = await get_auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Ingest guideline document
    ingest_payload = {
        "document_title": "Hospital Sepsis Protocol 2026",
        "content": "Initiate IV Ceftriaxone 2g immediately upon diagnosis of severe sepsis with hypotension.",
        "category": "sop"
    }
    ingest_resp = await client.post("/api/v1/ai/rag/ingest", json=ingest_payload, headers=headers)
    assert ingest_resp.status_code == 201
    assert ingest_resp.json()["chunks_indexed"] >= 1

    # 2. Query knowledgebase
    query_payload = {
        "question": "What is the recommended antibiotic for severe sepsis protocol?",
        "top_k": 3
    }
    query_resp = await client.post("/api/v1/ai/rag/query", json=query_payload, headers=headers)
    assert query_resp.status_code == 200
    query_data = query_resp.json()
    assert "answer" in query_data
    assert len(query_data["retrieved_sources"]) >= 1
