import requests
import pandas as pd
import asyncpg
import asyncio
import os
import aiohttp
from pathlib import Path

# =============================
# CONFIG
# =============================
# 50+ Indian Cities (Tier 1, Tier 2, and Alwar)
# IDs 1-4 were already used (Delhi, London, Tokyo, NYC). We will keep Delhi (ID 1) and append others.
# We will use IDs 100+ for the new Indian batch to avoid conflicts with existing demo cities if preferred,
# or just overwrite/append. Let's append with new IDs.

INDIAN_CITIES = [
    # Tier 1
    {"name": "New Delhi", "lat": 28.6139, "lon": 77.2090}, # Updated coords, logic handles duplication by name update usually or we check ID.
    {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777},
    {"name": "Bengaluru", "lat": 12.9716, "lon": 77.5946},
    {"name": "Chennai", "lat": 13.0827, "lon": 80.2707},
    {"name": "Kolkata", "lat": 22.5726, "lon": 88.3639},
    {"name": "Hyderabad", "lat": 17.3850, "lon": 78.4867},
    {"name": "Pune", "lat": 18.5204, "lon": 73.8567},
    {"name": "Ahmedabad", "lat": 23.0225, "lon": 72.5714},
    
    # Specific Request
    {"name": "Alwar", "lat": 27.5530, "lon": 76.6346},

    # Tier 2 & Others
    {"name": "Jaipur", "lat": 26.9124, "lon": 75.7873},
    {"name": "Surat", "lat": 21.1702, "lon": 72.8311},
    {"name": "Lucknow", "lat": 26.8467, "lon": 80.9462},
    {"name": "Kanpur", "lat": 26.4499, "lon": 80.3319},
    {"name": "Nagpur", "lat": 21.1458, "lon": 79.0882},
    {"name": "Indore", "lat": 22.7196, "lon": 75.8577},
    {"name": "Thane", "lat": 19.2183, "lon": 72.9781},
    {"name": "Bhopal", "lat": 23.2599, "lon": 77.4126},
    {"name": "Visakhapatnam", "lat": 17.6868, "lon": 83.2185},
    {"name": "Pimpri-Chinchwad", "lat": 18.6298, "lon": 73.7997},
    {"name": "Patna", "lat": 25.5941, "lon": 85.1376},
    {"name": "Vadodara", "lat": 22.3072, "lon": 73.1812},
    {"name": "Ghaziabad", "lat": 28.6692, "lon": 77.4538},
    {"name": "Ludhiana", "lat": 30.9010, "lon": 75.8573},
    {"name": "Agra", "lat": 27.1767, "lon": 78.0081},
    {"name": "Nashik", "lat": 19.9975, "lon": 73.7898},
    {"name": "Faridabad", "lat": 28.4089, "lon": 77.3178},
    {"name": "Meerut", "lat": 28.9845, "lon": 77.7064},
    {"name": "Rajkot", "lat": 22.3039, "lon": 70.8022},
    {"name": "Kalyan-Dombivli", "lat": 19.2403, "lon": 73.1305},
    {"name": "Vasai-Virar", "lat": 19.3919, "lon": 72.8397},
    {"name": "Varanasi", "lat": 25.3176, "lon": 82.9739},
    {"name": "Srinagar", "lat": 34.0837, "lon": 74.7973},
    {"name": "Aurangabad", "lat": 19.8762, "lon": 75.3433},
    {"name": "Dhanbad", "lat": 23.7957, "lon": 86.4304},
    {"name": "Amritsar", "lat": 31.6340, "lon": 74.8723},
    {"name": "Navi Mumbai", "lat": 19.0330, "lon": 73.0297},
    {"name": "Allahabad", "lat": 25.4358, "lon": 81.8463},
    {"name": "Ranchi", "lat": 23.3441, "lon": 85.3096},
    {"name": "Howrah", "lat": 22.5958, "lon": 88.2636},
    {"name": "Coimbatore", "lat": 11.0168, "lon": 76.9558},
    {"name": "Jabalpur", "lat": 23.1815, "lon": 79.9864},
    {"name": "Gwalior", "lat": 26.2183, "lon": 78.1828},
    {"name": "Vijayawada", "lat": 16.5062, "lon": 80.6480},
    {"name": "Jodhpur", "lat": 26.2389, "lon": 73.0243},
    {"name": "Madurai", "lat": 9.9252, "lon": 78.1198},
    {"name": "Raipur", "lat": 21.2514, "lon": 81.6296},
    {"name": "Kota", "lat": 25.2138, "lon": 75.8648},
    {"name": "Guwahati", "lat": 26.1445, "lon": 91.7362},
    {"name": "Chandigarh", "lat": 30.7333, "lon": 76.7794},
    {"name": "Solapur", "lat": 17.6599, "lon": 75.9064},
    {"name": "Hubli-Dharwad", "lat": 15.3647, "lon": 75.1240},
    {"name": "Mysore", "lat": 12.2958, "lon": 76.6394},
    {"name": "Tiruchirappalli", "lat": 10.7905, "lon": 78.7047},
    {"name": "Bareilly", "lat": 28.3670, "lon": 79.4304},
    {"name": "Aligarh", "lat": 27.8974, "lon": 78.0880},
    {"name": "Tiruppur", "lat": 11.1085, "lon": 77.3411},
    {"name": "Gurgaon", "lat": 28.4595, "lon": 77.0266},
    {"name": "Moradabad", "lat": 28.8386, "lon": 78.7733},
    {"name": "Jalandhar", "lat": 31.3260, "lon": 75.5762},
    {"name": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245}
]

# Generate IDs: 101 onwards
CITIES = []
for i, city in enumerate(INDIAN_CITIES):
    CITIES.append({
        "id": 101 + i,
        "name": city["name"],
        "lat": city["lat"],
        "lon": city["lon"]
    })

START_DATE = "1985-01-01"
END_DATE = "2024-12-31"
PARAMETERS = ["T2M", "PRECTOTCORR"]

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/climacast")

RAW_DIR = Path("data/raw")
PROC_DIR = Path("data/processed")
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR.mkdir(parents=True, exist_ok=True)

async def fetch_file(session, city):
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"
    params = {
        "start": START_DATE.replace("-", ""),
        "end": END_DATE.replace("-", ""),
        "latitude": city["lat"],
        "longitude": city["lon"],
        "community": "AG",
        "parameters": ",".join(PARAMETERS),
        "format": "JSON"
    }
    raw_file = RAW_DIR / f"power_{city['id']}_{city['lat']}_{city['lon']}.json"
    
    if raw_file.exists():
        # print(f"  - [{city['name']}] Found cached data.")
        pass
    else:
        print(f"  - [{city['name']}] Downloading...")
        async with session.get(url, params=params) as resp:
            resp.raise_for_status()
            data = await resp.json()
            import json
            with open(raw_file, "w") as f:
                json.dump(data, f, indent=2)

async def process_data(city):
    raw_file = RAW_DIR / f"power_{city['id']}_{city['lat']}_{city['lon']}.json"
    
    import json
    try:
        with open(raw_file) as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ [{city['name']}] File not found, skipping.")
        return None, None

    records = data["properties"]["parameter"]
    df = pd.DataFrame.from_dict(records)
    df.index = pd.to_datetime(df.index, format="%Y%m%d")
    df = df.replace(-999, pd.NA)
    for col in PARAMETERS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    
    df["month"] = df.index.month
    climatology = (
        df.groupby("month")[PARAMETERS]
        .mean()
        .reset_index()
        .round(1)
    )

    df["year"] = df.index.year
    yearly = (
        df.groupby("year")[PARAMETERS]
        .mean()
        .reset_index()
        .round(2)
    )
    return climatology, yearly

async def insert_db(pool, city, climatology, yearly):
    if climatology is None: return

    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO stations (id, name, latitude, longitude)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (id) DO UPDATE
            SET name = EXCLUDED.name, latitude = EXCLUDED.latitude, longitude = EXCLUDED.longitude
        """, city["id"], city["name"], city["lat"], city["lon"])

        await conn.execute("DELETE FROM monthly_climatology WHERE station_id=$1", city["id"])
        await conn.execute("DELETE FROM yearly_obs WHERE station_id=$1", city["id"])

        for _, row in climatology.iterrows():
            await conn.execute("""
                INSERT INTO monthly_climatology (station_id, month, variable, value)
                VALUES ($1, $2, 'T2M', $3)
                ON CONFLICT (station_id, month, variable) DO UPDATE SET value = EXCLUDED.value
            """, city["id"], int(row["month"]), float(row["T2M"]))
            await conn.execute("""
                INSERT INTO monthly_climatology (station_id, month, variable, value)
                VALUES ($1, $2, 'PRECTOTCORR', $3)
                ON CONFLICT (station_id, month, variable) DO UPDATE SET value = EXCLUDED.value
            """, city["id"], int(row["month"]), float(row["PRECTOTCORR"]))

        if yearly is not None:
            for _, row in yearly.iterrows():
                await conn.execute("""
                    INSERT INTO yearly_obs (station_id, year, variable, value)
                    VALUES ($1, $2, 'T2M', $3)
                    ON CONFLICT (station_id, year, variable) DO UPDATE SET value = EXCLUDED.value
                """, city["id"], int(row["year"]), float(row["T2M"]))
                await conn.execute("""
                    INSERT INTO yearly_obs (station_id, year, variable, value)
                    VALUES ($1, $2, 'PRECTOTCORR', $3)
                    ON CONFLICT (station_id, year, variable) DO UPDATE SET value = EXCLUDED.value
                """, city["id"], int(row["year"]), float(row["PRECTOTCORR"]))
async def process_city_full(session, pool, city, semaphore):
    async with semaphore:
        try:
            await fetch_file(session, city)
            clim, yearly = await process_data(city)
            await insert_db(pool, city, clim, yearly)
            print(f"✅ [{city['name']}] Done.")
        except Exception as e:
            print(f"❌ [{city['name']}] Failed: {e}")

async def main():
    print(f"🚀 Starting Ingestion for {len(CITIES)} cities...")
    
    # Create DB Pool
    pool = await asyncpg.create_pool(DATABASE_URL)
    
    # Limit concurrency to 3 to be nice to NASA
    semaphore = asyncio.Semaphore(3)
    
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
        tasks = [process_city_full(session, pool, city, semaphore) for city in CITIES]
        await asyncio.gather(*tasks)

    await pool.close()
    print("✨ All Cities Processed.")

if __name__ == "__main__":
    asyncio.run(main())
