package com.bioaccess.inference.dto;

import java.util.List;

public record BatchScoreResponse(List<Double> scores) {
}
