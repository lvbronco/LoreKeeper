"""Generate scene variations."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.router import build_writer_prompt
from app.services.writer import generate

router = APIRouter()


class GenerateBody(BaseModel):
    prompt: str


class VariationItem(BaseModel):
    text: str


class VariationsResponse(BaseModel):
    variations: list[VariationItem]
    context: str


@router.post("/variations", response_model=VariationsResponse)
def variations(body: GenerateBody):
    """Generate scene variation(s) using RAG + Writer. Returns 1 variation first."""
    try:
        prompt, canon_snippets = build_writer_prompt(body.prompt)
        text = generate(prompt)
        context_str = "\n".join(canon_snippets) if canon_snippets else ""
        return VariationsResponse(
            variations=[VariationItem(text=text)],
            context=context_str,
        )
    except Exception as e:
        raise HTTPException(500, str(e)) from e
