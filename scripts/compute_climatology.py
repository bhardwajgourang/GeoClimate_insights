import pandas as pd
from pathlib import Path

INPUT_FILE = Path("data/processed/delhi_daily.csv")
OUTPUT_FILE = Path("data/processed/delhi_monthly_climatology.csv")

print("📖 Loading daily climate data...")
df = pd.read_csv(INPUT_FILE)

# ✅ Parse date column
df["date"] = pd.to_datetime(df["date"])

# ✅ Force numeric (extra safe)
for col in ["T2M", "PRECTOTCORR"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("🔍 Data check:")
print(df.head())
print(df.dtypes)

# ✅ Compute month correctly
df["month"] = df["date"].dt.month

print("📊 Computing monthly climatology...")
climatology = (
    df
    .groupby("month")[["T2M", "PRECTOTCORR"]]
    .mean()
    .reset_index()
)

climatology.to_csv(OUTPUT_FILE, index=False)

print(f"✅ Monthly climatology saved to: {OUTPUT_FILE}")
print("\nFinal climatology:")
print(climatology)
