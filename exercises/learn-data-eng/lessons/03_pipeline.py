"""
Lesson 3: your first ETL pipeline (Extract -> Transform -> Load).

Run it:  uv run python lessons/03_pipeline.py

  Extract:   fetch hourly weather from the free Open-Meteo API (no key needed)
  Transform: clean the data and compute daily stats with pandas
  Load:      store it in DuckDB, a tiny analytics database in one file

Run it twice and the row count stays the same. The pipeline is
"idempotent": re-running it doesn't create duplicates. Real pipelines
must behave this way.
"""
from pathlib import Path

import duckdb
import pandas as pd
import requests

CITIES = {
    "Lisbon": (38.72, -9.14),
    "Porto":  (41.15, -8.61),
    "Madrid": (40.42, -3.70),
}
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "weather.duckdb"


def extract(city: str, lat: float, lon: float) -> pd.DataFrame:
    """Fetch the last 7 days of hourly temperature and rain for one city."""
    resp = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "hourly": "temperature_2m,precipitation",
            "past_days": 7,
            "forecast_days": 0,
        },
        timeout=30,
    )
    resp.raise_for_status()                 # raise an error on HTTP 4xx/5xx instead of failing silently
    hourly = resp.json()["hourly"]
    df = pd.DataFrame(hourly)
    df["city"] = city
    return df


def transform(raw: pd.DataFrame) -> pd.DataFrame:
    """Turn hourly rows into one row per city per day."""
    df = raw.rename(columns={"time": "ts", "temperature_2m": "temp_c", "precipitation": "rain_mm"})
    df["ts"] = pd.to_datetime(df["ts"])
    df = df.dropna(subset=["temp_c"])
    df["day"] = df["ts"].dt.date
    daily = (
        df.groupby(["city", "day"], as_index=False)
          .agg(temp_min=("temp_c", "min"),
               temp_max=("temp_c", "max"),
               temp_avg=("temp_c", "mean"),
               rain_mm=("rain_mm", "sum"))
    )
    daily["temp_avg"] = daily["temp_avg"].round(1)
    return daily


def load(daily: pd.DataFrame) -> None:
    """Upsert into DuckDB: replace any existing rows for the same city+day."""
    DB_PATH.parent.mkdir(exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS daily_weather (
                city VARCHAR, day DATE,
                temp_min DOUBLE, temp_max DOUBLE, temp_avg DOUBLE, rain_mm DOUBLE,
                PRIMARY KEY (city, day)
            )
        """)
        # DuckDB can query a pandas DataFrame directly by its variable name:
        con.execute("INSERT OR REPLACE INTO daily_weather SELECT * FROM daily")


def report() -> None:
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        print(con.sql("""
            SELECT city,
                   COUNT(*)                AS days,
                   ROUND(AVG(temp_avg), 1) AS avg_temp,
                   MAX(temp_max)           AS hottest,
                   ROUND(SUM(rain_mm), 1)  AS total_rain
            FROM daily_weather
            GROUP BY city
            ORDER BY avg_temp DESC
        """))


def main():
    frames = []
    for city, (lat, lon) in CITIES.items():
        print(f"extracting {city}...")
        frames.append(extract(city, lat, lon))
    raw = pd.concat(frames, ignore_index=True)
    print(f"extracted {len(raw)} hourly rows")

    daily = transform(raw)
    print(f"transformed into {len(daily)} daily rows")

    load(daily)
    print(f"loaded into {DB_PATH}\n")
    report()


if __name__ == "__main__":
    main()
