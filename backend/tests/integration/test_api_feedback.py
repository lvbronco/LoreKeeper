"""API integration tests: feedback deny."""
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.config import settings


@pytest.fixture
def temp_constraints_dir():
    with tempfile.TemporaryDirectory() as d:
        yield d


def test_feedback_deny(temp_constraints_dir):
    path = Path(temp_constraints_dir) / "negative_constraints.json"
    with patch("app.services.constraints._constraints_path", return_value=path):
        with patch("app.services.router.build_writer_prompt"):  # avoid get_negative_constraints file read in other tests
            client = TestClient(app)
            r = client.post("/feedback/deny", json={"reason": "Do not use modern slang"})
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert path.exists()
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["reasons"][0]["reason"] == "Do not use modern slang"


def test_feedback_deny_empty_reason():
    client = TestClient(app)
    r = client.post("/feedback/deny", json={"reason": "   "})
    assert r.status_code == 400
