# backend/app/api/stations.py
from fastapi import APIRouter, HTTPException
from app.schemas import StationOut
from app.db import crud
from typing import List

router = APIRouter(prefix="/api/stations", tags=["stations"])

@router.get("", response_model=List[StationOut])
async def list_stations():
    rows = await crud.list_stations()
    return rows

@router.get("/{station_id}", response_model=StationOut)
async def get_station(station_id: int):
    row = await crud.get_station(station_id)
    if not row:
        raise HTTPException(404, "station not found")
    return row
