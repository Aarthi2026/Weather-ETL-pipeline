    # Weather ETL Pipeline

![CI](https://github.com/Aarthi2026/Weather-ETL-pipeline/actions/workflows/ci.yml/badge.svg)

An end-to-end data pipeline that pulls daily weather for six Indian cities from the [Open-Meteo API](https://open-meteo.com/), cleans it with pandas, stores it in DuckDB and exports a CSV for a Power BI dashboard.

## Dashboard

![Power BI weather dashboard](Screenshot%20%281%29.png)

## Architecture

```
Open-Meteo API -> extract -> transform (pandas) -> load (DuckDB) -> CSV export -> Power BI
```

- **Scheduling:** Windows Task Scheduler runs the pipeline daily.
- **CI:** GitHub Actions runs the tests on pull requests and on pushes to `main`.

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.12 |
| Extract | requests |
| Transform | pandas |
| Storage | DuckDB |
| Visualisation | Power BI |
| Testing | pytest |
| CI | GitHub Actions |
| Scheduling | Windows Task Scheduler |

## Data

**Cities:** Delhi, Mumbai, Bengaluru, Kolkata, Hyderabad, Chennai

Each run fetches the previous 20 days plus the current day. The current day's values are forecasts and are replaced by later runs.

One row per city per day:

| Column | Meaning |
|---|---|
| `city`, `date` | Primary key |
| `temp_max`, `temp_min` | Daily maximum and minimum temperature (°C) |
| `temp_avg` | Mean of maximum and minimum, rounded to 2 decimals |
| `rain_mm` | Total precipitation in mm (missing values set to 0) |
| `pressure_hpa` | Mean sea-level pressure in hPa (missing values left empty) |

Rows with an invalid date or a missing temperature are dropped.

## Design decisions

- **Idempotent loads:** `PRIMARY KEY (city, date)` with `INSERT OR REPLACE`, so reruns never create duplicates.
- **Fault tolerance:** if one city's request or transformation fails, the error is logged and the other cities still load.
- **Logging:** messages go to the console and to `pipeline.log`.
- **Testing:** pytest covers missing rain and pressure, rounding, duplicate rows and bad dates.

## Getting started

```bash
git clone https://github.com/Aarthi2026/Weather-ETL-pipeline.git
cd Weather-ETL-pipeline
conda create -n weather python=3.12
conda activate weather
pip install -r requirements.txt
python pipeline.py
```

No API key is needed for this pipeline.

**Output**

- `data/weather.duckdb`: the database
- `export/daily_weather.csv`: the file used by Power BI

In Power BI, load the CSV once, then click **Refresh** to pick up new data.

## Running tests

```bash
python -m pytest
```

## Daily scheduling (Windows)

1. Open Task Scheduler and choose **Create Basic Task**.
2. Set the trigger to **Daily**.
3. Choose **Start a program**.
4. **Program:** the full path to `python.exe` in the `weather` environment.
5. **Arguments:** `pipeline.py`
6. **Start in:** the full path to the project folder.

## Project structure

```
.github/workflows/ci.yml   CI workflow
test/test_pipeline.py      Unit tests for transform()
pipeline.py                Extract, transform, load, export
pytest.ini                 pytest settings
requirements.txt           Dependencies
Screenshot (1).png         Dashboard screenshot
```

## Possible improvements

- Add value-range checks before loading
- Backfill history from Open-Meteo's archive API
- Move city settings to a config file
- Publish the dashboard online

    
