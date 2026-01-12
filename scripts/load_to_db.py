import asyncpg
import asyncio
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/climacast")

async def insert_station():
    print("🔌 Connecting to DB...")
    conn = await asyncpg.connect(DATABASE_URL)
    
    # Insert New Delhi
    # We assume 'stations' table exists from init_db startup
    print("📥 Inserting Station 'New Delhi'...")
    await conn.execute("""
        INSERT INTO stations (id, name, latitude, longitude)
        VALUES ($1, $2, $3, $4)
        ON CONFLICT (id) DO UPDATE
        SET name = EXCLUDED.name, latitude = EXCLUDED.latitude, longitude = EXCLUDED.longitude
    """, 1, "New Delhi (NASA Power)", 28.7041, 77.1025)
    
    print("✅ Station inserted/updated.")
    await conn.close()

if __name__ == "__main__":
    asyncio.run(insert_station())
