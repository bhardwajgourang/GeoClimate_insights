import requests
import json
import pandas as pd
from pathlib import Path

# =============================
# CONFIG (we start simple)
# =============================
LAT = 28.7041        # New Delhi
LON = 77.1025
START_DATE = "1985-01-01"
END_DATE = "2014-12-31"



PARAMETERS = [
    "T2M",        # Temperature at 2m (°C)
    "PRECTOTCORR"     # corrected Total precipitation (mm/day)
]

# =============================
# FOLDERS
# =============================
RAW_DIR = Path("data/raw")
PROC_DIR = Path("data/processed")

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR.mkdir(parents=True, exist_ok=True)

# =============================
# NASA POWER API CALL
# =============================
url = "https://power.larc.nasa.gov/api/temporal/daily/point"

params = {
    "start": START_DATE.replace("-", ""),
    "end": END_DATE.replace("-", ""),
    "latitude": LAT,
    "longitude": LON,
    "community": "AG",
    "parameters": ",".join(PARAMETERS),
    "format": "JSON"
}

print("📡 Downloading data from NASA POWER...")
response = requests.get(url, params=params, timeout=30)
response.raise_for_status()
data = response.json()

# =============================
# SAVE RAW JSON
# =============================
raw_file = RAW_DIR / f"power_daily_{LAT}_{LON}_{START_DATE[:4]}_{END_DATE[:4]}.json"

with open(raw_file, "w") as f:
    json.dump(data, f, indent=2)

print(f"✅ Raw data saved to: {raw_file}")

# =============================
# PROCESS DATA → CSV
# =============================
# =============================
# PROCESS DATA → CSV
# =============================
records = data["properties"]["parameter"]
print("Available parameters from NASA POWER:")
print(records.keys())

# Create DataFrame directly from dictionary
# Keys are dates (YYYYMMDD), Columns are parameters
df = pd.DataFrame.from_dict(records)

# Convert index to datetime
df.index = pd.to_datetime(df.index, format="%Y%m%d")
df.sort_index(inplace=True)

# Filter for desired parameters (just in case)
df = df[PARAMETERS]

# Handle -999 (NASA missing value code)
df = df.replace(-999, pd.NA)

df.index.name = "date"

csv_file = PROC_DIR / "delhi_daily.csv"
df.to_csv(csv_file)

print(f"✅ Processed CSV saved to: {csv_file}")
print("\nSample data:")
print(df.head())
