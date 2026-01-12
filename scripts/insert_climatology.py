import pandas as pd
import asyncpg
import asyncio
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/climacast"
)

STATION_ID = 1  # 🔴 change if your station id is different

CSV_PATH = "data/processed/delhi_monthly_climatology.csv"


async def insert_climatology():
    print("🔌 Connecting to database...")
    conn = await asyncpg.connect(DATABASE_URL)

    df = pd.read_csv(CSV_PATH)

    print("🧹 Clearing existing climatology for station...")
    await conn.execute(
        "DELETE FROM monthly_climatology WHERE station_id=$1",
        STATION_ID
    )

    print("📥 Inserting climatology rows...")
    for _, row in df.iterrows():
        await conn.execute(
            """
            INSERT INTO monthly_climatology
            (station_id, month, variable, value)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (station_id, month, variable) DO UPDATE
            SET value = EXCLUDED.value
            """,
            STATION_ID,
            int(row["month"]),
            "T2M",
            float(row["T2M"])
        )

        await conn.execute(
            """
            INSERT INTO monthly_climatology
            (station_id, month, variable, value)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (station_id, month, variable) DO UPDATE
            SET value = EXCLUDED.value
            """,
            STATION_ID,
            int(row["month"]),
            "PRECTOTCORR",
            float(row["PRECTOTCORR"])
        )

    await conn.close()
    print("✅ Monthly climatology inserted successfully.")


if __name__ == "__main__":
    asyncio.run(insert_climatology())
