# backend/app/db/crud.py
from typing import List, Optional, Dict, Any
import asyncpg
from app.config import settings

async def get_connection():
    return await asyncpg.connect(settings.DATABASE_URL)

# Stations
async def list_stations() -> List[Dict[str, Any]]:
    conn = await get_connection()
    try:
        rows = await conn.fetch("SELECT id, name, latitude, longitude FROM stations ORDER BY id")
        return [dict(r) for r in rows]
    finally:
        await conn.close()

async def get_station(station_id: int) -> Optional[Dict[str, Any]]:
    conn = await get_connection()
    try:
        row = await conn.fetchrow("SELECT id, name, latitude, longitude FROM stations WHERE id=$1", station_id)
        return dict(row) if row else None
    finally:
        await conn.close()

async def create_station(name: str, lat: float, lon: float, timezone: Optional[str] = None) -> int:
    conn = await get_connection()
    try:
        row = await conn.fetchrow(
            "INSERT INTO stations (name, latitude, longitude, timezone) VALUES ($1,$2,$3,$4) RETURNING id",
            name, lat, lon, timezone
        )
        return row["id"]
    finally:
        await conn.close()

# Daily observations upsert
async def upsert_daily_obs(station_id: int, obs_date: str, t2m: Optional[float], prectot: Optional[float], other: Optional[dict]):
    conn = await get_connection()
    try:
        await conn.execute("""
            INSERT INTO daily_obs (station_id, obs_date, t2m, prectot, other)
            VALUES ($1, $2::date, $3, $4, $5)
            ON CONFLICT (station_id, obs_date) DO UPDATE SET
              t2m = EXCLUDED.t2m,
              prectot = EXCLUDED.prectot,
              other = EXCLUDED.other;
        """, station_id, obs_date, t2m, prectot, other)
    finally:
        await conn.close()

# Climatology read/write
async def write_monthly_climatology(station_id: int, month: int, variable: str, value: float):
    conn = await get_connection()
    try:
        await conn.execute("""
            INSERT INTO monthly_climatology (station_id, month, variable, value)
            VALUES ($1,$2,$3,$4)
            ON CONFLICT (station_id, month, variable) DO UPDATE SET value = EXCLUDED.value
        """, station_id, month, variable, value)
    finally:
        await conn.close()

async def get_climatology_for_station(station_id: int):
    conn = await get_connection()
    try:
        rows = await conn.fetch("""
            SELECT month, variable, value FROM monthly_climatology
            WHERE station_id = $1 ORDER BY variable, month
        """, station_id)
        return [dict(r) for r in rows]
    finally:
        await conn.close()

async def write_yearly_obs(station_id: int, year: int, variable: str, value: float):
    conn = await get_connection()
    try:
        await conn.execute("""
            INSERT INTO yearly_obs (station_id, year, variable, value)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (station_id, year, variable) DO UPDATE SET value = EXCLUDED.value
        """, station_id, year, variable, value)
    finally:
        await conn.close()

async def get_yearly_obs(station_id: int) -> List[Dict[str, Any]]:
    conn = await get_connection()
    try:
        rows = await conn.fetch("""
            SELECT year, variable, value FROM yearly_obs
            WHERE station_id = $1 ORDER BY variable, year
        """, station_id)
        return [dict(r) for r in rows]
    finally:
        await conn.close()

# Simple aggregated stats
async def get_stats(station_id: int, start: str, end: str):
    conn = await get_connection()
    try:
        row = await conn.fetchrow("""
            SELECT AVG(t2m) AS t2m_mean, SUM(prectot) AS prectot_sum
            FROM daily_obs
            WHERE station_id=$1 AND obs_date BETWEEN $2::date AND $3::date
        """, station_id, start, end)
        return dict(row) if row else None
    finally:
        await conn.close()
