"""FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import canon, feedback, generate

app = FastAPI(
    title="LoreKeeper",
    description="RAG-constrained story writing assistant. OpenAPI 3.0 protocol.",
    version="0.1.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "canon", "description": "Story Bible: ingest, commit, search"},
        {"name": "generate", "description": "Scene variation generation"},
        {"name": "feedback", "description": "Negative constraints (deny with reason)"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(canon.router, prefix="/canon", tags=["canon"])
app.include_router(generate.router, prefix="/generate", tags=["generate"])
app.include_router(feedback.router, prefix="/feedback", tags=["feedback"])


@app.get("/health")
def health():
    return {"status": "ok"}
