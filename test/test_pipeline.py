import pandas as pd
import pytest

from pipeline import transform


def make_raw(rain=0.0, pressure=1012.0, date="2026-12-20", tmax=30.0, tmin=21.0):
    return pd.DataFrame({
        "time": [date],
        "temperature_2m_max": [tmax],
        "temperature_2m_min": [tmin],
        "precipitation_sum": [rain],
        "pressure_msl_mean": [pressure],
        "city": ["Delhi"],
    })


def test_missing_rain_becomes_zero():
    out = transform(make_raw(rain=None))
    assert out.loc[0, "rain_mm"] == 0


def test_missing_pressure_stays_empty():
    out = transform(make_raw(pressure=None))
    assert pd.isna(out.loc[0, "pressure_hpa"])


def test_average_is_rounded_to_two_decimals():
    out = transform(make_raw(tmax=30.0, tmin=21.111))
    assert out.loc[0, "temp_avg"] == pytest.approx(25.56)


def test_duplicate_rows_are_removed():
    raw = pd.concat([make_raw(), make_raw()], ignore_index=True)
    assert len(transform(raw)) == 1


def test_row_with_bad_date_is_dropped():
     assert len(transform(make_raw(date="not-a-date"))) == 0