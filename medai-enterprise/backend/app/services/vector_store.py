import os
import json
import math
import re
from typing import List, Dict, Any

EMBEDDINGS_DIR = "artifacts/embeddings"
INDEX_FILE = os.path.join(EMBEDDINGS_DIR, "vector_index.json")
os.makedirs(EMBEDDINGS_DIR, exist_ok=True)


class VectorStore:
    """Lightweight persistent vector store using TF-IDF term vector embeddings."""

    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self._load_index()

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r"\w+", text.lower())

    def _compute_vector(self, text: str) -> Dict[str, float]:
        tokens = self._tokenize(text)
        if not tokens:
            return {}
        total = len(tokens)
        freqs: Dict[str, float] = {}
        for t in tokens:
            freqs[t] = freqs.get(t, 0.0) + 1.0
        return {k: v / total for k, v in freqs.items()}

    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        intersection = set(vec1.keys()) & set(vec2.keys())
        if not intersection:
            return 0.0
        dot_product = sum(vec1[k] * vec2[k] for k in intersection)
        mag1 = math.sqrt(sum(v * v for v in vec1.values()))
        mag2 = math.sqrt(sum(v * v for v in vec2.values()))
        if mag1 == 0 or mag2 == 0:
            return 0.0
        return dot_product / (mag1 * mag2)

    def add_documents(self, title: str, chunks: List[str], category: str = "guideline"):
        """Index text chunks into vector store."""
        for idx, chunk in enumerate(chunks):
            vector = self._compute_vector(chunk)
            doc_item = {
                "id": f"{title}_{idx}",
                "title": title,
                "chunk_index": idx,
                "content": chunk,
                "category": category,
                "vector": vector,
            }
            self.documents.append(doc_item)
        self._save_index()

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Search vector index for query matching top-K chunks."""
        query_vec = self._compute_vector(query)
        if not query_vec or not self.documents:
            return []

        results = []
        for doc in self.documents:
            score = self._cosine_similarity(query_vec, doc["vector"])
            results.append({
                "score": round(score, 4),
                "title": doc["title"],
                "content": doc["content"],
                "category": doc["category"],
            })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def _save_index(self):
        with open(INDEX_FILE, "w", encoding="utf-8") as f:
            json.dump(self.documents, f, indent=2)

    def _load_index(self):
        if os.path.exists(INDEX_FILE):
            try:
                with open(INDEX_FILE, "r", encoding="utf-8") as f:
                    self.documents = json.load(f)
            except Exception:
                self.documents = []


vector_store = VectorStore()
