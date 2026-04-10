"""Optional two-vector cosine (same metric as batch_score for a single pair)."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.scoring import batch_cosine_scores

router = APIRouter(tags=["scoring"])


class CompareRequest(BaseModel):
    a: list[float] = Field(description="First embedding")
    b: list[float] = Field(description="Second embedding")


class CompareResponse(BaseModel):
    score: float = Field(description="Cosine similarity")


@router.post("/v1/vector/compare", response_model=CompareResponse)
def compare_vectors(req: CompareRequest) -> CompareResponse:
    if not req.a or len(req.a) != len(req.b):
        raise HTTPException(status_code=400, detail="vectors must be non-empty and same length")
    try:
        s = batch_cosine_scores(req.a, [req.b])
        return CompareResponse(score=s[0])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
