# LoreKeeper

RAG-constrained story writing assistant: local AI generates scene variations that adhere to your Story Bible (canon) and negative constraints.

## Stack

- **Backend:** Python 3.10+, FastAPI, ChromaDB, Ollama (embeddings + chat).
- **Frontend:** Vue 3, Vite, Pinia, TailwindCSS.

## Setup

### Backend

```bash
cd backend
python3 -m venv .venv
. .venv/bin/activate   # or: source .venv/Scripts/activate on Windows
pip install -r requirements.txt
cp .env.example .env  # optional: set OLLAMA_BASE_URL, CHROMA_PERSIST_DIR, models
```

### Frontend

```bash
cd frontend
npm install
```

### Ollama

Run [Ollama](https://ollama.com) locally with at least:

- One chat model (e.g. `ollama pull llama3.2`).
- One embedding model (e.g. `ollama pull nomic-embed-text`).

## Run

- **Backend:** `cd backend && . .venv/bin/activate && PYTHONPATH=. uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
- **Frontend:** `cd frontend && npm run dev` (Vite proxy forwards `/canon`, `/generate`, `/feedback` to backend).

Open http://localhost:5173. Paste Story Bible, click Ingest; enter a scene prompt, click Generate; use Add to Canon or Deny (with reason) on variations.

## API / OpenAPI

The backend exposes **OpenAPI 3.0**:

- **Schema:** `GET http://localhost:8000/openapi.json`
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

All routes have request/response models in the schema for codegen and documentation.

## Tests

- **Backend:** `cd backend && PYTHONPATH=. python -m pytest tests -v`
- **Frontend:** `cd frontend && npm run test:run`
- **All:** `./scripts/test_all.sh` or `make test`

## MVP Features

- RAG ingest and retrieval (Story Bible).
- Router assembles prompt from canon + negative constraints.
- Writer calls Ollama for one variation (expand to 3 in iteration).
- Add to Canon and Deny with reason (negative constraints store).
- Split-screen UI with optional Agent Log.

See [PRDs/Lore Keeper.md](PRDs/Lore%20Keeper.md) for full requirements and validation tests.
