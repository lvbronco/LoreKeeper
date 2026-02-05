"""Router: assemble prompt from RAG canon + negative constraints + user prompt."""
from app.services.constraints import get_negative_constraints
from app.services.rag import RAGService, get_rag


def build_writer_prompt(
    user_prompt: str,
    rag: RAGService | None = None,
    canon_top_k: int = 5,
) -> tuple[str, list[str]]:
    """Build the prompt for the Writer: canon context + avoid list + user prompt.
    Returns (full_prompt, list of canon snippets used for Agent Log).
    """
    rag = rag or get_rag()
    canon_chunks = rag.retrieve(user_prompt, top_k=canon_top_k)
    avoids = get_negative_constraints(limit=10)
    parts = []
    if canon_chunks:
        parts.append("## Story Bible (canon)\n")
        for i, c in enumerate(canon_chunks, 1):
            parts.append(f"{i}. {c}\n")
        parts.append("\n")
    if avoids:
        parts.append("## Avoid (do not do the following)\n")
        for a in avoids:
            parts.append(f"- {a}\n")
        parts.append("\n")
    parts.append("## Scene prompt\n")
    parts.append(user_prompt.strip())
    parts.append("\n\nWrite a single scene that follows the canon and avoids the listed items. Output only the scene text, no meta commentary.")
    return "".join(parts), canon_chunks
