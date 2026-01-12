from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
from app.db import crud
from app.services import gemini

router = APIRouter(prefix="/api/summary", tags=["ai"])

class SummaryRequest(BaseModel):
    station_id: int

class SummaryResponse(BaseModel):
    summary: str

@router.post("", response_model=SummaryResponse)
async def get_summary(req: SummaryRequest):
    # 1. Fetch Station & Data
    station = await crud.get_station(req.station_id)
    if not station:
        raise HTTPException(404, "Station not found")
        
    climatology = await crud.get_climatology_for_station(req.station_id)
    if not climatology:
        return {"summary": "Not enough data to generate a summary."}

    # 2. Prepare Stats for AI
    # Organize by month to compute simple stats
    t2m = [r["value"] for r in climatology if r["variable"] == "T2M"]
    precip = [r["value"] for r in climatology if r["variable"] == "PRECTOTCORR"]
    
    stats = {}
    if t2m and precip:
        stats["avg_temp"] = round(sum(t2m) / len(t2m), 1)
        stats["total_rain"] = int(sum(precip))
        
        # Simple analysis
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        
        hottest_idx = t2m.index(max(t2m))
        stats["hottest_month"] = f"{months[hottest_idx]} ({max(t2m)}°C)"
        
        wettest_idx = precip.index(max(precip))
        stats["wettest_month"] = f"{months[wettest_idx]} ({int(max(precip))}mm)"

    # 3. Call AI Service
    summary_text = await gemini.generate_climatology_summary(station["name"], stats)
    
    return {"summary": summary_text}
