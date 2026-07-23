from typing import List, Dict, Any
from app.services.vector_store import vector_store
from app.services.llm_service import llm_service
from app.schemas.ai import ChatMessage, RAGIngestResponse, RAGQueryResponse


class RAGService:
    def chunk_text(self, text: str, chunk_size: int = 300, overlap: int = 50) -> List[str]:
        """Split document text into overlapping chunks."""
        words = text.split()
        if len(words) <= chunk_size:
            return [text]

        chunks = []
        start = 0
        while start < len(words):
            end = start + chunk_size
            chunk = " ".join(words[start:end])
            chunks.append(chunk)
            start += chunk_size - overlap
        return chunks

    def ingest_document(self, title: str, content: str, category: str = "guideline") -> RAGIngestResponse:
        """Ingest and index document into vector store."""
        chunks = self.chunk_text(content)
        vector_store.add_documents(title=title, chunks=chunks, category=category)
        return RAGIngestResponse(document_title=title, chunks_indexed=len(chunks))

    async def query_rag(self, question: str, top_k: int = 3) -> RAGQueryResponse:
        """Contextual RAG: Retrieve top-K document chunks and augment LLM prompt."""
        retrieved_docs = vector_store.search(question, top_k=top_k)

        context_str = ""
        if retrieved_docs:
            context_blocks = [f"--- Source: {doc['title']} ---\n{doc['content']}" for doc in retrieved_docs]
            context_str = "\n\n".join(context_blocks)
        else:
            context_str = "No specific hospital guideline documents found in vector index."

        prompt_with_context = (
            f"Context from Hospital Guidelines:\n{context_str}\n\n"
            f"Question: {question}\n\n"
            f"Answer based on the guidelines above:"
        )

        messages = [ChatMessage(role="user", content=prompt_with_context)]
        chat_resp = await llm_service.generate_response(messages)

        return RAGQueryResponse(
            question=question,
            answer=chat_resp.response,
            retrieved_sources=retrieved_docs,
        )


rag_service = RAGService()
