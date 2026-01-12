# backend/app/schemas.py
from pydantic import BaseModel
from typing import List, Optional, Dict

class StationOut(BaseModel):
    id: int
    name: Optional[str]
    latitude: float
    longitude: float

class ClimatologyOut(BaseModel):
    # keys are variable names -> list of 12 monthly values (Jan..Dec)
    data: Dict[str, List[Optional[float]]]

class SummaryRequest(BaseModel):
    station_id: int
    start: str  # YYYY-MM-DD
    end: str    # YYYY-MM-DD
    variables: Optional[List[str]] = ["T2M", "PRECTOT"]

class ChatRequest(BaseModel):
    station_id: Optional[int]
    text: str
