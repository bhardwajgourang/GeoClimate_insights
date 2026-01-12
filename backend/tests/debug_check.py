# backend/tests/debug_check.py
import asyncio, os, sys, traceback

# make sure running from backend/ so imports work:
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import main as _main  # just to ensure app import runs (if crash happens at import, we'll see)
from app.db import crud

async def run():
    try:
        print("Testing DB connection + list_stations()...")
        res = await crud.list_stations()
        print("list_stations() returned:", res)
    except Exception as e:
        print("✅ Caught exception:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run())
