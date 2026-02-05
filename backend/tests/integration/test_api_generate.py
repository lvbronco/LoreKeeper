"""API integration tests: generate variations (mock Writer)."""
import tempfile
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.rag import RAGService
from tests.conftest import MockEmbeddingClient


@pytest.fixture
def temp_chroma_dir():
    with tempfile.TemporaryDirectory() as d:
        yield d


@pytest.fixture
def client_with_rag(temp_chroma_dir):
    rag = RAGService(persist_directory=temp_chroma_dir, embedding_client=MockEmbeddingClient(dimension=64))
    rag.ingest("The hero has a scar on his left cheek.")
    with patch("app.api.canon.get_rag", return_value=rag):
        with patch("app.services.router.get_rag", return_value=rag):
            with patch("app.api.generate.generate", return_value="The hero stood in the castle, his left cheek scarred."):
                yield TestClient(app)


def test_generate_variations(client_with_rag):
    r = client_with_rag.post("/generate/variations", json={"prompt": "Describe the hero."})
    assert r.status_code == 200
    data = r.json()
    assert "variations" in data
    assert len(data["variations"]) >= 1
    assert "left" in data["variations"][0]["text"].lower() or "scar" in data["variations"][0]["text"].lower()
    assert "context" in data
