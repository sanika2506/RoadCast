"""RoadCast HTTP API."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import corridors, saved_routes

app = FastAPI(title="RoadCast API", version="1.0.0")

origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
origins.extend(
    origin.strip().rstrip("/")
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-Commute-Key"],
)
app.include_router(corridors.router, prefix="/api")
app.include_router(saved_routes.router, prefix="/api")


@app.get("/api/health", tags=["Health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
