"""Integration tests: ingest -> search; commit -> search (Canon Update Test)."""
import tempfile
from pathlib import Path

import pytest

from app.services.rag import RAGService
from tests.conftest import MockEmbeddingClient


@pytest.fixture
def temp_dirs():
    with tempfile.TemporaryDirectory() as chroma_d:
        yield chroma_d


@pytest.fixture
def rag(temp_dirs):
    return RAGService(persist_directory=temp_dirs, embedding_client=MockEmbeddingClient(dimension=64))


def test_ingest_then_search(rag):
    """Ingest a small document, call retrieval, assert presence of expected text."""
    doc = "The kingdom of Eldoria lies in the north. The hero has a scar on his left cheek."
    n = rag.ingest(doc)
    assert n >= 1
    results = rag.retrieve("Where is Eldoria? Who is the hero?")
    assert len(results) >= 1
    combined = " ".join(results).lower()
    assert "eldoria" in combined or "scar" in combined or "left" in combined


def test_canon_update_commit_then_retrieve(rag):
    """Canon Update Test (PRD): commit new chunk, then retrieve; assert new chunk appears."""
    rag.ingest("Initial canon: The story begins in a village.")
    new_sentence = "The hero accepted the quest and left the village at dawn."
    n = rag.ingest(new_sentence)
    assert n >= 1
    results = rag.retrieve("What did the hero do at dawn?")
    assert len(results) >= 1
    combined = " ".join(results).lower()
    assert "dawn" in combined or "left" in combined or "quest" in combined
