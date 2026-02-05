"""PRD validation tests (Section 8): RAG Accuracy and Canon Update."""
import tempfile
from unittest.mock import patch, MagicMock

import pytest

from app.services.rag import RAGService, get_rag
from app.services.router import build_writer_prompt
from app.services.writer import generate
from tests.conftest import MockEmbeddingClient


@pytest.fixture
def rag_with_scar_fact():
    with tempfile.TemporaryDirectory() as d:
        rag = RAGService(persist_directory=d, embedding_client=MockEmbeddingClient(dimension=64))
        rag.ingest("The hero has a scar on his left cheek.")
        yield rag


def test_prd_rag_accuracy_retrieval(rag_with_scar_fact):
    """RAG Accuracy Test (PRD §8): fact in bible -> query -> retrieval contains fact."""
    results = rag_with_scar_fact.retrieve("Describe the hero.", top_k=5)
    assert len(results) >= 1
    combined = " ".join(results).lower()
    assert "scar" in combined
    assert "left" in combined


def test_prd_rag_accuracy_writer_prompt_contains_canon(rag_with_scar_fact):
    """RAG Accuracy: Writer prompt assembled by Router contains canon (scar, left)."""
    prompt, canon_snippets = build_writer_prompt("Describe the hero.", rag=rag_with_scar_fact)
    assert "scar" in " ".join(canon_snippets).lower() or "scar" in prompt.lower()
    assert "left" in " ".join(canon_snippets).lower() or "left" in prompt.lower()


def test_prd_canon_update_retrieval():
    """Canon Update Test (PRD §8): commit new text, then retrieve; new content appears."""
    with tempfile.TemporaryDirectory() as d:
        rag = RAGService(persist_directory=d, embedding_client=MockEmbeddingClient(dimension=64))
        rag.ingest("Chapter one: The village was quiet.")
        rag.ingest("The hero accepted the quest and left at dawn. This is new canon.")
        results = rag.retrieve("What happened at dawn?")
        assert len(results) >= 1
        combined = " ".join(results).lower()
        assert "dawn" in combined or "quest" in combined or "left" in combined
