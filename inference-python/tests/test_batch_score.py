import numpy as np
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_voice_batch_score_perfect_match():
    probe = [1.0, 0.0, 0.0]
    gallery = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]
    r = client.post("/v1/voice/batch_score", json={"probe": probe, "gallery": gallery})
    assert r.status_code == 200
    scores = r.json()["scores"]
    assert np.isclose(scores[0], 1.0)
    assert scores[1] < 0.01
