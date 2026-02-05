"""Unit tests for RAG service: chunking, ingest, retrieve."""
import pytest

from app.services.rag import RAGService, _chunk_text


def test_chunk_text_empty():
    assert _chunk_text("") == []
    assert _chunk_text("   \n  ") == []


def test_chunk_text_single_short():
    text = "The hero has a scar on his left cheek."
    chunks = _chunk_text(text, chunk_size=512, overlap=64)
    assert len(chunks) == 1
    assert "scar" in chunks[0] and "left" in chunks[0]


def test_chunk_text_splits_long():
    text = "A" * 100 + "\n\n" + "B" * 100
    chunks = _chunk_text(text, chunk_size=80, overlap=10)
    assert len(chunks) >= 2


def test_rag_ingest_then_retrieve(rag_service):
    """Ingest a fact, then retrieve by query; PRD-style RAG accuracy (known fact retrievable)."""
    fact = "The hero has a scar on his left cheek."
    n = rag_service.ingest(fact)
    assert n >= 1
    results = rag_service.retrieve("describe the hero", top_k=5)
    assert len(results) >= 1
    combined = " ".join(results).lower()
    assert "scar" in combined
    assert "left" in combined


def test_rag_retrieve_empty_query(rag_service):
    rag_service.ingest("Some canon.")
    assert rag_service.retrieve("") == []
    assert rag_service.retrieve("   ") == []


def test_rag_ingest_empty(rag_service):
    assert rag_service.ingest("") == 0
    assert rag_service.ingest("   \n  ") == 0
