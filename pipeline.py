import logging
from pathlib import Path

import duckdb
import pandas as pd
import requests

CITIES = {
    "Delhi": (28.61, 77.21),
    "Mumbai": (19.08, 72.88),
    "Bengaluru": (12.97, 77.59),
    "Kolkata": (22.57, 88.36),
    "Hyderabad": (17.38, 78.48),
    "Chennai": (13.08, 80.27),
}
DB_PATH = Path("data/weather.duckdb")
CSV_PATH = Path("export/daily_weather.csv")
URL = "https://api.open-meteo.com/v1/forecast"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", 
                     handlers=[logging.FileHandler("pipeline.log"), logging.StreamHandler()],
    force=True,)


def extract(city, lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,pressure_msl_mean",
        "timezone": "Asia/Kolkata",
        "past_days": 20,
        "forecast_days": 1,
    }
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()
    df = pd.DataFrame(response.json()["daily"])
    df["city"] = city
    return df


def transform(df):
    df = df.rename(columns={
        "time": "date",
        "temperature_2m_max": "temp_max",
        "temperature_2m_min": "temp_min",
        "precipitation_sum": "rain_mm",
        "pressure_msl_mean": "pressure_hpa",
    })
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "temp_max", "temp_min"])
    df["rain_mm"] = df["rain_mm"].fillna(0)
    df = df.drop_duplicates(subset=["city", "date"])
    df["temp_avg"] = ((df["temp_max"] + df["temp_min"]) / 2).round(2)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    return df[["city", "date", "temp_max", "temp_min", "temp_avg", "rain_mm", "pressure_hpa"]]


def load(df):
    DB_PATH.parent.mkdir(exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS daily_weather (
                city VARCHAR, date DATE,
                temp_max DOUBLE, temp_min DOUBLE, temp_avg DOUBLE,
                rain_mm DOUBLE, pressure_hpa DOUBLE,
                PRIMARY KEY (city, date)
            )
        """)
        conn.register("new_data", df)
        conn.execute("""
            INSERT OR REPLACE INTO daily_weather
            SELECT city, CAST(date AS DATE), temp_max, temp_min, temp_avg, rain_mm, pressure_hpa
            FROM new_data
        """)


def export_csv():
    CSV_PATH.parent.mkdir(exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as conn:
        conn.execute(f"""
            COPY (SELECT * FROM daily_weather ORDER BY city, date)
            TO '{CSV_PATH.as_posix()}' (HEADER, DELIMITER ',')
        """)


def run():
    frames = []
    for city, (lat, lon) in CITIES.items():
        try:
            frames.append(transform(extract(city, lat, lon)))
            logging.info("Fetched %s", city)
        except Exception as e:
            logging.error("Failed for %s: %s", city, e)

    if not frames:
        raise SystemExit("No data fetched, nothing to load")

    df = pd.concat(frames, ignore_index=True)
    load(df)
    export_csv()
    logging.info("Loaded %d rows", len(df))


if __name__ == "__main__":
    run()