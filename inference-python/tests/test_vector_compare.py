from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_vector_compare():
    r = client.post("/v1/vector/compare", json={"a": [1.0, 0.0], "b": [1.0, 0.0]})
    assert r.status_code == 200
    assert abs(r.json()["score"] - 1.0) < 1e-6
