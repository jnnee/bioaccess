"""Pure math batch scoring: cosine similarity between probe and each gallery vector."""

import numpy as np


def batch_cosine_scores(probe: list[float], gallery: list[list[float]]) -> list[float]:
    if not gallery:
        return []
    p = np.asarray(probe, dtype=np.float64)
    n = np.linalg.norm(p)
    if n <= 0:
        raise ValueError("probe L2 norm is zero")
    p = p / n
    scores = []
    for row in gallery:
        g = np.asarray(row, dtype=np.float64)
        gn = np.linalg.norm(g)
        if gn <= 0:
            scores.append(float("-inf"))
            continue
        g = g / gn
        scores.append(float(np.dot(p, g)))
    return scores
