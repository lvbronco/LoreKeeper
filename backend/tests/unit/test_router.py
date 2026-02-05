"""Unit tests for Router: assembled prompt contains canon and avoid list."""
import pytest

from app.services.router import build_writer_prompt
from app.services.rag import RAGService
from tests.conftest import MockEmbeddingClient
import tempfile
import json
from pathlib import Path
from unittest.mock import patch

from app.services import constraints


@pytest.fixture
def rag_with_canon(temp_chroma_dir):
    mock_embed = MockEmbeddingClient(dimension=64)
    rag = RAGService(persist_directory=temp_chroma_dir, embedding_client=mock_embed)
    rag.ingest("The hero has a scar on his left cheek. The setting is a medieval castle.")
    return rag


def test_build_writer_prompt_includes_canon(rag_with_canon):
    prompt, canon_snippets = build_writer_prompt("Describe the hero.", rag=rag_with_canon, canon_top_k=5)
    assert "## Story Bible (canon)" in prompt
    assert "## Scene prompt" in prompt
    assert "Describe the hero." in prompt
    assert len(canon_snippets) >= 1
    combined = " ".join(canon_snippets).lower()
    assert "scar" in combined or "left" in combined


def test_build_writer_prompt_includes_avoid_list(rag_with_canon):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        path = Path(f.name)
        json.dump({"reasons": [{"reason": "Do not use modern slang", "created_at": 0}]}, f)
    try:
        with patch.object(constraints, "_constraints_path", return_value=path):
            prompt, _ = build_writer_prompt("Write a scene.", rag=rag_with_canon)
        assert "## Avoid" in prompt
        assert "Do not use modern slang" in prompt
    finally:
        path.unlink(missing_ok=True)


def test_build_writer_prompt_no_canon_no_avoids(temp_chroma_dir):
    mock_embed = MockEmbeddingClient(dimension=64)
    rag = RAGService(persist_directory=temp_chroma_dir, embedding_client=mock_embed)
    # No ingest - empty canon. Mock constraints to return empty.
    with patch.object(constraints, "get_negative_constraints", return_value=[]):
        prompt, canon_snippets = build_writer_prompt("Write a scene.", rag=rag)
    assert canon_snippets == []
    assert "## Scene prompt" in prompt
    assert "Write a scene." in prompt
