"""Canon (Story Bible) API: ingest, commit, search."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.rag import get_rag

router = APIRouter()


class IngestBody(BaseModel):
    text: str


class CommitBody(BaseModel):
    text: str


class ChunksResponse(BaseModel):
    chunks_added: int


class SearchResponse(BaseModel):
    documents: list[str]


@router.post("/ingest", response_model=ChunksResponse)
def ingest(body: IngestBody):
    """Ingest raw text into the RAG (Story Bible)."""
    try:
        rag = get_rag()
        n = rag.ingest(body.text)
        return ChunksResponse(chunks_added=n)
    except Exception as e:
        raise HTTPException(500, str(e)) from e


@router.post("/commit", response_model=ChunksResponse)
def commit(body: CommitBody):
    """Add selected variation to canon (RAG)."""
    try:
        rag = get_rag()
        n = rag.ingest(body.text)
        return ChunksResponse(chunks_added=n)
    except Exception as e:
        raise HTTPException(500, str(e)) from e


@router.get("/search", response_model=SearchResponse)
def search(q: str = "", k: int = 5):
    """Search canon for Agent Log / debugging."""
    if not q.strip():
        return SearchResponse(documents=[])
    try:
        rag = get_rag()
        docs = rag.retrieve(q.strip(), top_k=k)
        return SearchResponse(documents=docs)
    except Exception as e:
        raise HTTPException(500, str(e)) from e
