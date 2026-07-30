import asyncio
from app.config import settings
import asyncpg

DDL = """
CREATE TABLE IF NOT EXISTS stations (
  id SERIAL PRIMARY KEY,
  name TEXT,
  latitude DOUBLE PRECISION NOT NULL,
  longitude DOUBLE PRECISION NOT NULL,
  timezone TEXT
);

CREATE TABLE IF NOT EXISTS daily_obs (
  id BIGSERIAL PRIMARY KEY,
  station_id INT REFERENCES stations(id),
  obs_date DATE NOT NULL,
  t2m DOUBLE PRECISION,
  prectot DOUBLE PRECISION,
  other JSONB,
  UNIQUE (station_id, obs_date)
);

CREATE TABLE IF NOT EXISTS monthly_climatology (
  id SERIAL PRIMARY KEY,
  station_id INT REFERENCES stations(id),
  month INT NOT NULL, -- 1..12
  variable TEXT NOT NULL,
  value DOUBLE PRECISION,
  UNIQUE (station_id, month, variable)
);

CREATE TABLE IF NOT EXISTS yearly_obs (
  id SERIAL PRIMARY KEY,
  station_id INT REFERENCES stations(id),
  year INT NOT NULL,
  variable TEXT NOT NULL,
  value DOUBLE PRECISION,
  UNIQUE (station_id, year, variable)
);
"""

async def create_tables():
    conn = await asyncpg.connect(settings.DATABASE_URL)
    try:
        await conn.execute(DDL)
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(create_tables())
