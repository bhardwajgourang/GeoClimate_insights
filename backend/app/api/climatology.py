# backend/app/api/climatology.py
from fastapi import APIRouter, HTTPException
from app.schemas import ClimatologyOut
from app.db import crud
from typing import Dict, List, Any

router = APIRouter(prefix="/api/climatology", tags=["climatology"])

@router.get("/{station_id}", response_model=ClimatologyOut)
async def get_climatology(station_id: int):
    rows = await crud.get_climatology_for_station(station_id)
    if not rows:
        raise HTTPException(404, "No climatology found for station")
    out = {}
    for r in rows:
        var = r["variable"]
        month = int(r["month"])
        out.setdefault(var, [None]*12)[month-1] = r["value"]
    return {"data": out}
