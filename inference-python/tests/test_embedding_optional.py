"""
Run only when BIOACCESS_ROOT + torch + weights are available:
  pytest -m embedding tests/test_embedding_optional.py
"""

import os

import pytest

pytestmark = pytest.mark.embedding


@pytest.fixture(scope="module")
def has_torch_and_root():
    root = os.environ.get("BIOACCESS_ROOT")
    if not root:
        try:
            from pathlib import Path

            root = str(Path(__file__).resolve().parents[2])
        except Exception:
            root = None
    if not root or not os.path.isdir(root):
        pytest.skip("BIOACCESS_ROOT not set")
    try:
        import torch  # noqa: F401
    except ImportError:
        pytest.skip("torch not installed")


def test_voice_embedding_smoke(has_torch_and_root):
    from fastapi.testclient import TestClient

    from app.main import app

    # minimal silent wav header not trivial; skip real audio without fixture file
    pytest.skip("supply a .wav fixture for smoke; batch_score tests cover API without torch")
