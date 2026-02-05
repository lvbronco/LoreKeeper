"""API integration tests: canon ingest, commit, search via FastAPI TestClient."""
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.rag import RAGService, get_rag
from tests.conftest import MockEmbeddingClient


@pytest.fixture
def temp_chroma_dir():
    with tempfile.TemporaryDirectory() as d:
        yield d


@pytest.fixture
def client_with_rag(temp_chroma_dir):
    rag = RAGService(persist_directory=temp_chroma_dir, embedding_client=MockEmbeddingClient(dimension=64))
    with patch("app.api.canon.get_rag", return_value=rag):
        with patch("app.services.router.get_rag", return_value=rag):
            yield TestClient(app)


def test_canon_ingest(client_with_rag):
    r = client_with_rag.post("/canon/ingest", json={"text": "The hero has a scar on his left cheek."})
    assert r.status_code == 200
    data = r.json()
    assert data["chunks_added"] >= 1


def test_canon_commit(client_with_rag):
    r = client_with_rag.post("/canon/commit", json={"text": "She walked into the castle."})
    assert r.status_code == 200
    assert r.json()["chunks_added"] >= 1


def test_canon_search(client_with_rag):
    client_with_rag.post("/canon/ingest", json={"text": "The dragon lives in the mountain."})
    r = client_with_rag.get("/canon/search", params={"q": "dragon", "k": 3})
    assert r.status_code == 200
    docs = r.json().get("documents", [])
    assert len(docs) >= 1
    assert "dragon" in " ".join(docs).lower()


def test_canon_search_empty_q(client_with_rag):
    r = client_with_rag.get("/canon/search", params={"q": ""})
    assert r.status_code == 200
    assert r.json()["documents"] == []
