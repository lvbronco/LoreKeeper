"""Feedback API: deny with reason (negative constraints)."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.constraints import add_negative_constraint

router = APIRouter()


class DenyBody(BaseModel):
    reason: str


class StatusResponse(BaseModel):
    status: str


@router.post("/deny", response_model=StatusResponse)
def deny(body: DenyBody):
    """Record a deny reason for negative constraints."""
    if not body.reason.strip():
        raise HTTPException(400, "reason is required")
    try:
        add_negative_constraint(body.reason)
        return StatusResponse(status="ok")
    except Exception as e:
        raise HTTPException(500, str(e)) from e
