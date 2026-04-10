"""Embedding endpoints backed by repo MVector / FaceBoxes+ArcFace."""

import logging

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.runtime import bioaccess_models as bm

logger = logging.getLogger(__name__)
router = APIRouter(tags=["embeddings"])


class EmbeddingResponse(BaseModel):
    embedding: list[float] = Field(description="Feature vector from the original model")


@router.post("/v1/voice/embedding", response_model=EmbeddingResponse)
async def voice_embedding(
    file: UploadFile = File(..., description="Audio file (.wav, .flac, …) or raw .pcm LE int16 mono"),
    sample_rate: int = 16000,
) -> EmbeddingResponse:
    try:
        data = await file.read()
        if not data:
            raise ValueError("empty file")
        vec = bm.voice_embedding_from_bytes(data, file.filename or "audio.bin", pcm_sample_rate=sample_rate)
        return EmbeddingResponse(embedding=vec)
    except FileNotFoundError as e:
        logger.warning("Voice model path: %s", e)
        raise HTTPException(status_code=503, detail=str(e)) from e
    except Exception as e:  # noqa: BLE001
        logger.exception("voice embedding failed")
        msg = str(e)
        if "音频太短" in msg or "min_duration" in msg:
            raise HTTPException(status_code=400, detail=msg) from e
        raise HTTPException(status_code=400, detail=msg) from e


@router.post("/v1/face/embedding", response_model=EmbeddingResponse)
async def face_embedding(
    file: UploadFile = File(..., description="JPEG/PNG image"),
) -> EmbeddingResponse:
    try:
        data = await file.read()
        if not data:
            raise ValueError("empty file")
        vec = bm.face_embedding_from_bytes(data)
        return EmbeddingResponse(embedding=vec)
    except FileNotFoundError as e:
        logger.warning("Face model path: %s", e)
        raise HTTPException(status_code=503, detail=str(e)) from e
    except ValueError as e:
        code = str(e)
        if code == "no_face":
            raise HTTPException(status_code=422, detail="no face detected") from e
        if code == "multiple_faces":
            raise HTTPException(status_code=422, detail="multiple faces; need exactly one") from e
        raise HTTPException(status_code=400, detail=code) from e
    except Exception as e:  # noqa: BLE001
        logger.exception("face embedding failed")
        raise HTTPException(status_code=400, detail=str(e)) from e
