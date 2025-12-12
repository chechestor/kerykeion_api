from fastapi import APIRouter, HTTPException, Response
from pathlib import Path
from app.schemas.models import (
    NatalRequest,
    TransitRequest2,
    SynastryRequest,
    GenericResponse,
)
from app.services.astro_service import AstroService

router = APIRouter()
svc = AstroService()

# Путь к HTML файлу со справкой
HELP_HTML_PATH = Path(__file__).parent / "help.html"

@router.get("/help", tags=["meta"])
def help():
    """Return brief contract descriptions for available endpoints."""
    try:
        with open(HELP_HTML_PATH, "r", encoding="utf-8") as f:
            html_content = f.read()
        return Response(content=html_content, media_type="text/html")
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Help file not found")

@router.post("/natal", response_model=GenericResponse, tags=["astrology"])
def natal(req: NatalRequest):
    try:
        res = svc.calc_natal(req.dict())
        return {"ok": True, "payload": res, "error": None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/transits", response_model=GenericResponse, tags=["astrology"])
def transits(req: TransitRequest2):
    try:
        res = svc.calc_transits(req.dict())
        return {"ok": True, "payload": res, "error": None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/synastry", response_model=GenericResponse, tags=["astrology"])
def synastry(req: SynastryRequest):
    try:
        res = svc.calc_synastry(req.dict())
        return {"ok": True, "payload": res, "error": None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
