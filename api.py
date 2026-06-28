from fastapi import FastAPI, Header, HTTPException
from geoagro.schemas import FarmerRequest, AdvisoryResponse
from geoagro.orchestrator import MasterGeoAgroOrchestrator
from geoagro.config import settings


app = FastAPI(
    title="GeoAgro 2.0 Multi-AI Agent API",
    description="APSIM-focused Multi-AI Agent orchestrator for GeoAgro applications.",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "service": "GeoAgro 2.0 Multi-AI Agent API",
        "status": "running",
        "crop_modeling": "APSIM Next Generation only",
        "docs": "/docs"
    }


@app.post("/advisory", response_model=AdvisoryResponse)
def advisory(req: FarmerRequest, x_api_token: str | None = Header(default=None)):
    if settings.app_env == "production" and x_api_token != settings.api_token:
        raise HTTPException(status_code=401, detail="Invalid API token")

    return MasterGeoAgroOrchestrator().run(req)


@app.post("/expert/approve")
def expert_approve(payload: dict):
    """
    Placeholder endpoint for expert dashboard.
    Production:
    - Save expert decision.
    - Update recommendation status.
    - Feed correction back into learning database.
    """
    return {
        "status": "approved",
        "payload": payload,
        "message": "Expert validation recorded. Connect this endpoint to GeoAgro expert dashboard database."
    }
