"""FastAPI app entrypoint for Kerykeion microservice.
Run with: uvicorn app.main:app --host 0.0.0.0 --port 8000
"""
from fastapi import FastAPI
from app.api.endpoints import router as api_router
from app.core.config import settings

app = FastAPI(
    title="Kerykeion Microservice",
    description="Microservice wrapping Kerykeion astrology library — endpoints: /natal, /transits, /synastry",
    version="0.1.0",
)

app.include_router(api_router, prefix="/api")

@app.get("/healthz", tags=["health"])
def healthz():
    return {"status": "ok", "service": "kerykeion-microservice", "env": settings.ENV}
