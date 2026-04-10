from fastapi import FastAPI

from app.routers import batch_score, embeddings, health, vector_compare, video_algo

app = FastAPI(
    title="BioAccess Inference",
    description="Algorithms only: health, batch_score, embeddings, vector compare, video→wav (optional moviepy).",
    version="0.3.0",
)

app.include_router(health.router)
app.include_router(batch_score.router)
app.include_router(vector_compare.router)
app.include_router(embeddings.router)
app.include_router(video_algo.router)
