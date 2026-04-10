from pydantic import BaseModel, Field


class BatchScoreRequest(BaseModel):
    probe: list[float]
    gallery: list[list[float]]


class BatchScoreResponse(BaseModel):
    scores: list[float] = Field(description="Similarity score per gallery row (higher = more similar if cosine)")


class HealthResponse(BaseModel):
    status: str = "ok"
    models_loaded: bool = False
    message: str = ""
