"""Pytest fixtures."""
import tempfile
from pathlib import Path

import pytest

from app.services.rag import RAGService


class MockEmbeddingClient:
    """Returns deterministic fake embeddings (same length for Chroma)."""

    def __init__(self, dimension: int = 64):
        self.dimension = dimension

    def embed(self, texts: list[str]) -> list[list[float]]:
        # Deterministic: hash text to get a repeatable vector
        return [self._vec(t) for t in texts]

    def _vec(self, text: str) -> list[float]:
        h = hash(text) % (2**31)
        return [(h + i) % 100 / 100.0 for i in range(self.dimension)]


@pytest.fixture
def mock_embed():
    return MockEmbeddingClient(dimension=64)


@pytest.fixture
def temp_chroma_dir():
    with tempfile.TemporaryDirectory() as d:
        yield d


@pytest.fixture
def rag_service(mock_embed, temp_chroma_dir):
    return RAGService(persist_directory=temp_chroma_dir, embedding_client=mock_embed)
