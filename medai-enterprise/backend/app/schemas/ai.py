from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Dict, Any


class ChatMessage(BaseModel):
    role: str  # "system", "user", "assistant"
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.3
    max_tokens: Optional[int] = 500


class ChatResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    response: str
    model_used: str
    disclaimer: str = "MedAI is an educational & clinical decision support tool, not a substitute for professional medical judgment."


class RAGIngestRequest(BaseModel):
    document_title: str
    content: str
    category: Optional[str] = "clinical_guideline"


class RAGIngestResponse(BaseModel):
    document_title: str
    chunks_indexed: int
    status: str = "success"


class RAGQueryRequest(BaseModel):
    question: str
    top_k: Optional[int] = 3


class RAGQueryResponse(BaseModel):
    question: str
    answer: str
    retrieved_sources: List[Dict[str, Any]]
    disclaimer: str = "RAG context retrieved from hospital knowledge documents."
