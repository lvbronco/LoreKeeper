"""Unit tests for Writer: mock Ollama, assert response and error handling."""
from unittest.mock import patch, MagicMock
import pytest
import httpx

from app.services.writer import generate, generate_multiple


def test_generate_returns_mocked_response():
    fake_response = {"response": "The hero stood in the castle, his left cheek scarred by battle."}
    with patch("app.services.writer.httpx.Client") as mock_client_cls:
        mock_response = MagicMock()
        mock_response.json.return_value = fake_response
        mock_response.raise_for_status = MagicMock()
        mock_client = MagicMock()
        mock_client.post.return_value = mock_response
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client_cls.return_value = mock_client
        result = generate("Describe the hero.")
    assert "left cheek" in result
    assert "scarred" in result or "scar" in result


def test_generate_handles_ollama_down():
    with patch("app.services.writer.httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.post.side_effect = httpx.ConnectError("Connection refused")
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client_cls.return_value = mock_client
        with pytest.raises(httpx.ConnectError):
            generate("Describe the hero.")


def test_generate_multiple_returns_list():
    fake_response = {"response": "Scene text here."}
    with patch("app.services.writer.generate", return_value="Scene text here.") as mock_gen:
        results = generate_multiple("Write a scene.", count=3)
    assert len(results) == 3
    assert all(r == "Scene text here." for r in results)
    assert mock_gen.call_count == 3
