# Weather-ETL-pipeline

\# Weather ETL Pipeline



!\[CI](https://github.com/Aarthi2026/Weather-ETL-pipeline/actions/workflows/ci.yml/badge.svg)



An end-to-end data pipeline that pulls daily weather for six Indian cities from the

Open-Meteo API, cleans it with pandas, stores it in DuckDB, and feeds a Power BI dashboard.

It runs automatically every day and is tested on every push.



\## Dashboard

!\[Dashboard](Screenshot (1).png)



\## Architecture

```

Open-Meteo API -> extract -> transform (pandas) -> load (DuckDB) -> CSV export -> Power BI

&#x20;                                 ^

&#x20;             Windows Task Scheduler (daily)      GitHub Actions (tests on push)

```



\## Tech stack

| Layer | Tool |

|---|---|

| Language | Python 3.12 |

| Extract | requests (Open-Meteo API) |

| Transform | pandas |

| Storage | DuckDB |

| Visualization | Power BI |

| Testing | pytest |

| CI | GitHub Actions |

| Scheduling | Windows Task Scheduler |



\## Data

Cities: Delhi, Mumbai, Bengaluru, Kolkata, Hyderabad, Chennai. One row per city per day.



| Column | Meaning |

|---|---|

| city, date | Primary key |

| temp\_max, temp\_min | Daily max and min temperature (C) |

| temp\_avg | Average of max and min, rounded to 2 decimals |

| rain\_mm | Total rainfall (missing values set to 0) |

| pressure\_hpa | Mean sea-level pressure (missing values left empty) |



\## Design decisions

\- \*\*Idempotent loads:\*\* `PRIMARY KEY (city, date)` with `INSERT OR REPLACE`, so rerunning never creates duplicates.

\- \*\*Fault tolerant:\*\* if one city's request fails, it is logged and the rest still load.

\- \*\*Logging:\*\* messages go to the console and to `pipeline.log`.

\- \*\*Tested:\*\* pytest covers the transform rules (missing values, rounding, duplicates, bad dates).

\- \*\*Automated:\*\* tests run on every push; the pipeline runs daily on a schedule.



\## Run it

```

conda create -n weather python=3.12

conda activate weather

pip install -r requirements.txt

python pipeline.py

python -m pytest

```

Output: `data/weather.duckdb` and `export/daily\_weather.csv`. In Power BI, load the CSV and click Refresh to update.



\## Project structure

```

.github/workflows/ci.yml   CI: runs tests on every push

tests/test\_pipeline.py     unit tests for transform()

pipeline.py                extract, transform, load, export

pytest.ini                 pytest settings

requirements.txt           dependencies

Screenshot (1).png         dashboard screenshot

```



\## Possible improvements

\- Add data-quality checks (value ranges) before loading

\- Backfill historical data from Open-Meteo's archive API

\- Move city settings to a config file

\- Publish the dashboard online

