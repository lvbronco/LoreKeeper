"""Negative constraints store: deny reasons for Writer to avoid."""
import json
import time
from pathlib import Path

from app.config import settings


def _constraints_path() -> Path:
    return Path(settings.chroma_persist_dir).parent / "negative_constraints.json"


def get_negative_constraints(limit: int = 20) -> list[str]:
    """Return recent deny reasons (negative constraints)."""
    path = _constraints_path()
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("reasons", [])
        if isinstance(items, list):
            # Each item: {"reason": "...", "created_at": "..."}
            reasons = [x.get("reason", "") for x in items if isinstance(x, dict) and x.get("reason")]
            return list(dict.fromkeys(reasons))[-limit:]  # dedupe by order, take last N
        return []
    except (json.JSONDecodeError, OSError):
        return []


def add_negative_constraint(reason: str) -> None:
    """Append a deny reason to the store."""
    path = _constraints_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    items: list[dict] = []
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data.get("reasons", [])
            if not isinstance(items, list):
                items = []
        except (json.JSONDecodeError, OSError):
            items = []
    items.append({"reason": reason.strip(), "created_at": time.time()})
    path.write_text(json.dumps({"reasons": items}, indent=2), encoding="utf-8")
