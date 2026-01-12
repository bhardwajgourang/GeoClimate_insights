# backend/tests/run_quicktest.py
import asyncio, time, os, sys
sys.path.insert(0, os.path.abspath("."))

from app.db import crud
import requests

API_BASE = "http://127.0.0.1:8000"

async def main():
    name = f"quicktest_{int(time.time())}"
    print("Creating station in DB via crud.create_station...")
    station_id = await crud.create_station(name, 28.7041, 77.1025)
    print("Inserted station id:", station_id)
    r = requests.get(f"{API_BASE}/api/stations", timeout=5)
    print("API /api/stations returned:", r.json())
    if any(s.get("id")==station_id or s.get("name")==name for s in r.json()):
        print("✅ Test passed — station visible via API.")
    else:
        print("❌ Station not found in API response.")

if __name__ == "__main__":
    asyncio.run(main())

