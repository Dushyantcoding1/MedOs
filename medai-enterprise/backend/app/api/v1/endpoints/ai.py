from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.ai import (
    ChatRequest,
    ChatResponse,
    RAGIngestRequest,
    RAGIngestResponse,
    RAGQueryRequest,
    RAGQueryResponse,
)
from app.services.llm_service import llm_service
from app.services.rag_service import rag_service
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def medical_chat_assistant(
    chat_in: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    """Medical AI Assistant chat endpoint for clinical copilot guidance."""
    return await llm_service.generate_response(chat_in.messages)


@router.post("/rag/ingest", response_model=RAGIngestResponse, status_code=status.HTTP_201_CREATED)
async def ingest_hospital_document(
    ingest_in: RAGIngestRequest,
    current_user: User = Depends(get_current_user),
):
    """Upload and index hospital guidelines into vector search index."""
    return rag_service.ingest_document(
        title=ingest_in.document_title,
        content=ingest_in.content,
        category=ingest_in.category,
    )


@router.post("/rag/query", response_model=RAGQueryResponse)
async def query_rag_knowledgebase(
    query_in: RAGQueryRequest,
    current_user: User = Depends(get_current_user),
):
    """Query hospital guidelines using RAG vector search + LLM augmentation."""
    return await rag_service.query_rag(
        question=query_in.question,
        top_k=query_in.top_k or 3,
    )
