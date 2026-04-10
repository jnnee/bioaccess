package com.bioaccess.inference.dto;

import java.util.List;

/**
 * Request body for Python /v1/voice/batch_score and /v1/face/batch_score.
 */
public record BatchScoreRequest(List<Double> probe, List<List<Double>> gallery) {
}
