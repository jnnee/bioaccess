from fastapi import APIRouter, HTTPException

from app.schemas import BatchScoreRequest, BatchScoreResponse
from app.services.scoring import batch_cosine_scores

router = APIRouter(tags=["scoring"])


def _score(req: BatchScoreRequest) -> BatchScoreResponse:
    if not req.probe:
        raise HTTPException(status_code=400, detail="probe is empty")
    for i, row in enumerate(req.gallery):
        if len(row) != len(req.probe):
            raise HTTPException(
                status_code=400,
                detail=f"gallery row {i} length {len(row)} != probe length {len(req.probe)}",
            )
    try:
        scores = batch_cosine_scores(req.probe, req.gallery)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return BatchScoreResponse(scores=scores)


@router.post("/v1/voice/batch_score", response_model=BatchScoreResponse)
def voice_batch_score(req: BatchScoreRequest) -> BatchScoreResponse:
    """Algorithm-only: cosine similarity. Same math as face if embeddings are L2-normalizable vectors."""
    return _score(req)


@router.post("/v1/face/batch_score", response_model=BatchScoreResponse)
def face_batch_score(req: BatchScoreRequest) -> BatchScoreResponse:
    return _score(req)
