# backend/app/services/ingest.py
import requests
import pandas as pd
from typing import List
from app.db import crud
import datetime

POWER_BASE = "https://power.larc.nasa.gov/api/temporal/daily/point"

def download_power_json(lat: float, lon: float, start: str, end: str, variables: List[str]):
    params = {
        "start": start.replace("-", ""),
        "end": end.replace("-", ""),
        "latitude": lat,
        "longitude": lon,
        "community": "AG",
        "parameters": ",".join(variables),
        "format": "JSON",
        "time-standard": "UTC"
    }
    r = requests.get(POWER_BASE, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def json_to_dataframe(json_data) -> pd.DataFrame:
    params = json_data["properties"]["parameter"]
    # choose a representative variable's keys to build index
    first_key = next(iter(params.keys()))
    dates = list(params[first_key].keys())
    df = pd.DataFrame(index=pd.to_datetime(dates))
    for var, series in params.items():
        s = pd.Series(series)
        s.index = pd.to_datetime(s.index)
        df[var] = s.astype(float)
    df.index.name = "date"
    return df

async def ingest_station_to_db(station_name: str, lat: float, lon: float,
                               start: str, end: str, variables: List[str]):
    # create station
    station_id = await crud.create_station(station_name, lat, lon)
    j = download_power_json(lat, lon, start, end, variables)
    df = json_to_dataframe(j)
    # iterate and upsert
    for idx, row in df.iterrows():
        date_str = idx.date().isoformat()
        t2m = row.get("T2M")
        prectot = row.get("PRECTOT")
        # pack other variables if any
        other = {k: float(v) for k, v in row.items() if k not in ("T2M", "PRECTOT")}
        await crud.upsert_daily_obs(station_id, date_str, t2m, prectot, other)
    return station_id

def compute_monthly_climatology_from_df(df):
    df = df.copy()
    df["month"] = df.index.month
    climatology = df.groupby("month").mean().drop(columns=["month"], errors="ignore")
    climatology = climatology.reindex(range(1,13))
    return climatology

async def ingest_and_compute_climatology(station_name: str, lat: float, lon: float,
                               start: str, end: str, variables: List[str]):
    station_id = await ingest_station_to_db(station_name, lat, lon, start, end, variables)
    # redownload to compute stats locally (or reuse previous df if refactored)
    j = download_power_json(lat, lon, start, end, variables)
    df = json_to_dataframe(j)
    clim = compute_monthly_climatology_from_df(df)
    # write climatology to DB
    for var in clim.columns:
        for month in range(1,13):
            val = clim.at[month, var]
            if pd.isna(val):
                continue
            await crud.write_monthly_climatology(station_id, month, var, float(val))
    return station_id
