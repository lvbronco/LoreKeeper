"""RAG service: ingest text into vector store, retrieve by query."""
import re
import uuid
from typing import Protocol

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import settings


def _chunk_text(text: str, chunk_size: int = 512, overlap: int = 64) -> list[str]:
    """Split text into overlapping chunks (by characters, trying paragraph boundaries)."""
    text = text.strip()
    if not text:
        return []
    chunks: list[str] = []
    # Prefer splitting on double newline, then single newline, then space
    paragraphs = re.split(r"\n\s*\n", text)
    current: list[str] = []
    current_len = 0
    for p in paragraphs:
        p = p.strip()
        if not p:
            continue
        if current_len + len(p) + 1 <= chunk_size and current:
            current.append(p)
            current_len += len(p) + 1
        else:
            if current:
                chunk = "\n".join(current)
                if chunk:
                    chunks.append(chunk)
            # Start new chunk; allow overlap by keeping tail of previous
            if current and overlap > 0:
                tail = "\n".join(current)[-overlap:].strip()
                if tail:
                    current = [tail]
                    current_len = len(tail)
                else:
                    current = []
                    current_len = 0
            else:
                current = []
                current_len = 0
            # If single paragraph is longer than chunk_size, split by sentences
            if len(p) > chunk_size:
                sentences = re.split(r"(?<=[.!?])\s+", p)
                for s in sentences:
                    if current_len + len(s) + 1 <= chunk_size:
                        current.append(s)
                        current_len += len(s) + 1
                    else:
                        if current:
                            chunks.append("\n".join(current))
                            current = []
                            current_len = 0
                        if len(s) > chunk_size:
                            for i in range(0, len(s), chunk_size - overlap):
                                chunks.append(s[i : i + chunk_size])
                        else:
                            current = [s]
                            current_len = len(s)
            else:
                current.append(p)
                current_len += len(p) + 1
    if current:
        chunks.append("\n".join(current))
    return chunks


class EmbeddingClient(Protocol):
    """Protocol for embedding provider (Ollama or mock)."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        ...


class OllamaEmbeddingClient:
    """Ollama embedding client."""

    def __init__(self, base_url: str | None = None, model: str | None = None):
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.model = model or settings.ollama_embed_model

    def embed(self, texts: list[str]) -> list[list[float]]:
        import httpx

        if not texts:
            return []
        with httpx.Client(timeout=60.0) as client:
            r = client.post(
                f"{self.base_url}/api/embed",
                json={"model": self.model, "input": texts if len(texts) > 1 else texts[0]},
            )
            r.raise_for_status()
            data = r.json()
            embeddings = data.get("embeddings")
            if isinstance(embeddings, list) and embeddings and isinstance(embeddings[0], list):
                return embeddings
            if isinstance(embeddings, list) and embeddings and isinstance(embeddings[0], (int, float)):
                return [embeddings]
            return []


# Chroma collection name for canon
CANON_COLLECTION = "canon"


class RAGService:
    """Ingest and retrieve canon using ChromaDB and configurable embedding client."""

    def __init__(
        self,
        persist_directory: str | None = None,
        embedding_client: EmbeddingClient | None = None,
    ):
        self.persist_directory = str(persist_directory or settings.chroma_path)
        self._client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._embed = embedding_client or OllamaEmbeddingClient()
        self._collection = self._client.get_or_create_collection(
            CANON_COLLECTION,
            metadata={"description": "Story Bible canon"},
        )

    def ingest(self, text: str, chunk_size: int = 512, overlap: int = 64) -> int:
        """Chunk text, embed, and add to vector store. Returns number of chunks added."""
        chunks = _chunk_text(text, chunk_size=chunk_size, overlap=overlap)
        if not chunks:
            return 0
        embeddings = self._embed.embed(chunks)
        if len(embeddings) != len(chunks):
            raise ValueError("Embedding count mismatch")
        ids = [str(uuid.uuid4()) for _ in chunks]
        self._collection.add(ids=ids, embeddings=embeddings, documents=chunks)
        return len(chunks)

    def retrieve(self, query: str, top_k: int = 5) -> list[str]:
        """Embed query, run similarity search, return document chunks."""
        if not query.strip():
            return []
        emb = self._embed.embed([query.strip()])
        if not emb:
            return []
        results = self._collection.query(
            query_embeddings=emb,
            n_results=min(top_k, self._collection.count()),
            include=["documents"],
        )
        docs = results.get("documents")
        if not docs or not docs[0]:
            return []
        return list(docs[0])


# Singleton for app use; tests can replace or inject a different RAGService
_rag: RAGService | None = None


def get_rag(embedding_client: EmbeddingClient | None = None) -> RAGService:
    global _rag
    if _rag is None:
        _rag = RAGService(embedding_client=embedding_client)
    return _rag
