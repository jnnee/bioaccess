"""
Load FaceBoxes + ArcFace + MVector from the bioAccess repo. No business logic.

Set BIOACCESS_ROOT to the repo root (parent of VoiceprintRecognition/, arcface_pytorch_main/, ...).
Default: three levels above this file → inference-python/.. = repo root.
"""

from __future__ import annotations

import io
import logging
import os
import sys
import threading
from pathlib import Path
from typing import Any, Callable, Optional

import numpy as np

logger = logging.getLogger(__name__)

_lock = threading.RLock()

_voice_predictor: Any = None
_face_net: Any = None
_arcface_model: Any = None
_face_device: Any = None
_face_detect_fn: Optional[Callable[..., Any]] = None


def bioaccess_root() -> Path:
    """
    Root used to resolve VoiceprintRecognition/, FaceBoxes_pytorch_master/, etc.
    Override with BIOACCESS_ROOT. Optionally set MODEL_ROOT to the same value for
    deployments that only mount model trees (synonym with BIOACCESS_ROOT).
    """
    env = os.environ.get("BIOACCESS_ROOT") or os.environ.get("MODEL_ROOT")
    if env:
        return Path(env).resolve()
    # inference-python/app/runtime/bioaccess_models.py -> parents[3] = repo root
    return Path(__file__).resolve().parents[3]


def _ensure_repo_on_path(root: Path) -> None:
    candidates = [root, root / "VoiceprintRecognition"]
    for candidate in candidates:
        s = str(candidate)
        if s not in sys.path:
            sys.path.insert(0, s)


def get_voice_predictor():
    global _voice_predictor
    with _lock:
        if _voice_predictor is not None:
            return _voice_predictor
        import torch

        root = bioaccess_root()
        _ensure_repo_on_path(root)
        cfg = root / "VoiceprintRecognition" / "configs" / "tdnn.yml"
        model_dir = root / "VoiceprintRecognition" / "models" / "TDNN_big" / "best_model"
        if not cfg.is_file():
            raise FileNotFoundError(f"Voice config not found: {cfg}")
        pth_file = model_dir / "model.pth"
        if not pth_file.is_file():
            raise FileNotFoundError(f"Voice model not found: {pth_file}")
        model_path = model_dir

        from VoiceprintRecognition.mvector.predict import MVectorPredictor

        use_gpu = torch.cuda.is_available()
        _voice_predictor = MVectorPredictor(
            configs=str(cfg),
            threshold=0.1,
            audio_db_path=None,
            model_path=str(model_path),
            use_gpu=use_gpu,
        )
        logger.info("MVectorPredictor loaded (use_gpu=%s)", use_gpu)
        return _voice_predictor


def get_face_stack():
    """Returns (face_net, arcface, device, predict_num_fn)."""
    global _face_net, _arcface_model, _face_device, _face_detect_fn
    with _lock:
        if _face_net is not None:
            return _face_net, _arcface_model, _face_device, _face_detect_fn

        import torch
        from FaceBoxes_pytorch_master.models.faceboxes import FaceBoxes
        from FaceBoxes_pytorch_master.predict import load_model as load_faceboxes_model
        from FaceBoxes_pytorch_master.predict import predict_num
        from arcface_pytorch_main.arcface import Arcface

        root = bioaccess_root()
        _ensure_repo_on_path(root)
        weights = root / "FaceBoxes_pytorch_master" / "weights" / "FaceBoxes.pth"
        if not weights.is_file():
            raise FileNotFoundError(f"FaceBoxes weights not found: {weights}")

        _face_device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        load_to_cpu = _face_device.type == "cpu"
        net = FaceBoxes(phase="test", size=None, num_classes=2)
        net = load_faceboxes_model(net, str(weights), load_to_cpu)
        net.eval()
        net = net.to(_face_device)

        arc = Arcface(cuda=torch.cuda.is_available())
        _face_net = net
        _arcface_model = arc
        _face_detect_fn = predict_num
        logger.info("FaceBoxes + Arcface loaded (device=%s)", _face_device)
        return _face_net, _arcface_model, _face_device, _face_detect_fn


def voice_embedding_from_bytes(data: bytes, filename: str, pcm_sample_rate: int = 16000) -> list[float]:
    """WAV (any soundfile format) or raw little-endian PCM int16 mono."""
    pred = get_voice_predictor()
    import soundfile as sf

    name = (filename or "").lower()

    # 安全转换音频字节流（修复长度不匹配）
    def safe_int16_from_bytes(data):
        # 确保字节数是 2 的整数倍（int16 = 2字节）
        length = len(data)
        if length % 2 != 0:
            data = data[:-1]  # 截掉最后一个字节，对齐
        return np.frombuffer(data, dtype=np.int16)
    if name.endswith(".wav") or name.endswith(".flac") or name.endswith(".ogg"):
        wav, sr = sf.read(io.BytesIO(data), dtype="float32")
        if wav.ndim > 1:
            wav = wav.mean(axis=1)
        feat = pred.predict(audio_data=wav.astype(np.float32), sample_rate=int(sr))
    else:
        pcm = safe_int16_from_bytes(data).astype(np.float32) / 32768.0
        feat = pred.predict(audio_data=pcm, sample_rate=pcm_sample_rate)

    return [float(x) for x in np.asarray(feat).ravel()]


def face_embedding_from_bytes(data: bytes) -> list[float]:
    import cv2
    from PIL import Image

    net, arc, device, detect = get_face_stack()
    pil = Image.open(io.BytesIO(data)).convert("RGB")
    faces = detect(pil, net, device)
    if not faces:
        raise ValueError("no_face")
    if len(faces) > 1:
        raise ValueError("multiple_faces")

    bgr = faces[0]
    pil_face = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    raw = arc.get_embedding(image=pil_face)
    if not raw:
        raise ValueError("empty embedding")
    # ArcFace: batch (1, dim).tolist() → [[...]]; sometimes flat list
    if isinstance(raw[0], list):
        vec = raw[0]
    else:
        vec = raw
    return [float(x) for x in vec]


def models_wired() -> bool:
    """True if heavy models are already loaded in this process."""
    return _voice_predictor is not None and _face_net is not None
