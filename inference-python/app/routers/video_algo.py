"""Extract audio from video (algorithm only — same idea as legacy process_video_*)."""

import io
import logging
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["video"])


@router.post("/v1/video/extract_wav")
async def video_extract_wav(
    file: UploadFile = File(..., description="Video file (mp4, avi, ...)"),
    sample_rate: int = 16000,
) -> StreamingResponse:
    try:
        from moviepy import VideoFileClip
    except ImportError as e:
        raise HTTPException(
            status_code=501,
            detail="moviepy not installed; pip install moviepy at repo root",
        ) from e

    suffix = Path(file.filename or "video.bin").suffix or ".mp4"
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="empty upload")

    tmp_in = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
    tmp_out = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    try:
        tmp_in.write(data)
        tmp_in.flush()
        clip = VideoFileClip(tmp_in.name)
        try:
            if clip.audio is None:
                raise HTTPException(status_code=422, detail="video has no audio track")
            clip.audio.write_audiofile(
                tmp_out.name, fps=sample_rate, nbytes=2, codec="pcm_s16le", logger=None
            )
        finally:
            clip.close()
        wav_bytes = Path(tmp_out.name).read_bytes()
        return StreamingResponse(
            io.BytesIO(wav_bytes),
            media_type="audio/wav",
            headers={"Content-Disposition": f'attachment; filename="{Path(file.filename).stem}.wav"'},
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("video_extract_wav failed")
        raise HTTPException(status_code=400, detail=str(e)) from e
    finally:
        Path(tmp_in.name).unlink(missing_ok=True)
        Path(tmp_out.name).unlink(missing_ok=True)
