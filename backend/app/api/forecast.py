from fastapi import APIRouter, HTTPException
from app.services import forecast as forecast_service

router = APIRouter(prefix="/api/forecast", tags=["forecast"])


@router.get("/{station_id}")
async def get_forecast(station_id: int):
    data = await forecast_service.get_forecast(station_id)
    if not data:
        raise HTTPException(404, "No yearly data found for this station. Re-run the pipeline first.")
    return data
