import os

from fastapi import APIRouter

from app.runtime import bioaccess_models as bm
from app.schemas import HealthResponse

router = APIRouter(tags=["health"])

MODELS_LOADED = os.environ.get("BIOACCESS_MODELS_LOADED", "").lower() in ("1", "true", "yes")


def _repo_probe() -> tuple[bool, str]:
    root = bm.bioaccess_root()
    checks = [
        root / "VoiceprintRecognition" / "configs" / "tdnn.yml",
        root / "FaceBoxes_pytorch_master" / "weights" / "FaceBoxes.pth",
        root / "arcface_pytorch_main" / "arcface.py",
    ]
    missing = [str(p) for p in checks if not p.exists()]
    if missing:
        return False, f"BIOACCESS_ROOT={root}; missing: {missing[:2]}..."
    return True, f"BIOACCESS_ROOT={root}"


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    ok, hint = _repo_probe()
    loaded = MODELS_LOADED or bm.models_wired()
    return HealthResponse(
        status="ok" if ok else "degraded",
        models_loaded=loaded,
        message=(
            "embeddings: POST /v1/voice/embedding, /v1/face/embedding (multipart file); "
            + hint
        ),
    )
