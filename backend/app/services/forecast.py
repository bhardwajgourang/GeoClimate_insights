import pandas as pd
from prophet import Prophet
from app.db import crud

FORECAST_YEARS = 15  # predict 15 years beyond last data point


async def get_forecast(station_id: int) -> dict:
    rows = await crud.get_yearly_obs(station_id)
    if not rows:
        return {}

    df = pd.DataFrame(rows)
    result = {}

    for variable in df["variable"].unique():
        var_df = df[df["variable"] == variable][["year", "value"]].dropna()
        if len(var_df) < 5:
            continue

        prophet_df = pd.DataFrame({
            "ds": pd.to_datetime(var_df["year"].astype(str)),
            "y": var_df["value"].values,
        })

        model = Prophet(
            yearly_seasonality=False,
            weekly_seasonality=False,
            daily_seasonality=False,
            changepoint_prior_scale=0.05,  # conservative — avoids wild extrapolation
        )
        model.fit(prophet_df)

        last_year = int(var_df["year"].max())
        future_years = pd.date_range(
            start=f"{last_year + 1}-01-01",
            periods=FORECAST_YEARS,
            freq="YS",
        )
        future = pd.DataFrame({"ds": future_years})
        forecast = model.predict(future)

        result[variable] = {
            "historical": [
                {"year": int(r["year"]), "value": round(float(r["value"]), 2)}
                for _, r in var_df.iterrows()
            ],
            "forecast": [
                {
                    "year": int(row["ds"].year),
                    "value": round(float(row["yhat"]), 2),
                    "lower": round(float(row["yhat_lower"]), 2),
                    "upper": round(float(row["yhat_upper"]), 2),
                }
                for _, row in forecast.iterrows()
            ],
        }

    return result
