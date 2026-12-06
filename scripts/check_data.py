"""
check_data.py

Validates data/raw/bike_hours.csv and data/raw/bike_days.csv from the
Seoul bikes v1 package (Neps Academy, file 111; original source: Seoul Bike
Sharing Demand, UCI Machine Learning Repository, CC BY 4.0).

Checks performed:
  1. Expected columns are present in each file.
  2. Data types / value ranges are sane (hour in 0-23, no negative counts,
     dates parse, categorical columns take only the documented values).
  3. Missing values, per column.
  4. Primary-key uniqueness (date+hour for the hourly table, date for the
     daily table).
  5. Cross-consistency: rebuilding the daily table from the hourly table
     and comparing it to the provided bike_days.csv, to confirm the two
     files describe the same underlying observations at different
     resolutions (not two independent sources).
  6. Counts how many days/hours the service was not operating, since that
     split drives the filtering decisions used later in analysis.py.

Writes a human-readable log to outputs/data_checks.txt and does not modify
the files in data/raw/.
"""
import sys
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
OUT_DIR = Path(__file__).resolve().parent.parent / "outputs"
OUT_DIR.mkdir(exist_ok=True)

HOURLY_COLS = [
    "date", "rental_count", "hour", "temperature_c", "humidity_pct",
    "wind_speed_m_s", "visibility_10m", "dew_point_c",
    "solar_radiation_mj_m2", "rainfall_mm", "snowfall_cm", "season",
    "holiday", "functioning", "is_operating",
]
DAILY_COLS = [
    "date", "mean_temperature_c", "rental_count", "recorded_hours",
    "operating_hours",
]


def log(lines, msg):
    print(msg)
    lines.append(msg)


def check_columns(df, expected, name, lines):
    missing = [c for c in expected if c not in df.columns]
    extra = [c for c in df.columns if c not in expected]
    log(lines, f"[{name}] columns present: {list(df.columns)}")
    if missing:
        log(lines, f"[{name}] MISSING expected columns: {missing}")
    else:
        log(lines, f"[{name}] all expected columns present.")
    if extra:
        log(lines, f"[{name}] extra columns beyond the dictionary: {extra}")


def check_missing(df, name, lines):
    na_counts = df.isna().sum()
    total_na = int(na_counts.sum())
    log(lines, f"[{name}] missing values per column:\n{na_counts.to_string()}")
    log(lines, f"[{name}] total missing cells: {total_na}")


def check_key_uniqueness(df, keys, name, lines):
    dup = df.duplicated(subset=keys).sum()
    log(lines, f"[{name}] key {keys}: {dup} duplicate row(s) on this key "
                f"(expected 0). Unique key values: {df.drop_duplicates(subset=keys).shape[0]} "
                f"of {df.shape[0]} rows.")


def check_ranges(hourly, lines):
    bad_hour = hourly[(hourly["hour"] < 0) | (hourly["hour"] > 23)]
    log(lines, f"[bike_hours] rows with hour outside 0-23: {len(bad_hour)}")

    neg_rentals = hourly[hourly["rental_count"] < 0]
    log(lines, f"[bike_hours] rows with negative rental_count: {len(neg_rentals)}")

    bad_season = set(hourly["season"].unique()) - {"Winter", "Spring", "Summer", "Autumn"}
    log(lines, f"[bike_hours] unexpected season values: {sorted(bad_season) if bad_season else 'none'}")

    bad_holiday = set(hourly["holiday"].unique()) - {"Holiday", "No Holiday"}
    log(lines, f"[bike_hours] unexpected holiday values: {sorted(bad_holiday) if bad_holiday else 'none'}")

    bad_func = set(hourly["functioning"].unique()) - {"Yes", "No"}
    log(lines, f"[bike_hours] unexpected functioning values: {sorted(bad_func) if bad_func else 'none'}")

    mismatch = hourly[(hourly["functioning"] == "Yes") != (hourly["is_operating"] == True)]
    log(lines, f"[bike_hours] rows where is_operating disagrees with functioning: {len(mismatch)}")

    try:
        parsed = pd.to_datetime(hourly["date"], format="%Y-%m-%d", errors="raise")
        log(lines, f"[bike_hours] date column parses as YYYY-MM-DD for all rows. "
                    f"Range: {parsed.min().date()} to {parsed.max().date()}")
    except Exception as e:
        log(lines, f"[bike_hours] DATE PARSE FAILURE: {e}")


def check_operating_split(hourly, daily, lines):
    hours_off = int((~hourly["is_operating"]).sum())
    log(lines, f"[bike_hours] non-operating hourly records: {hours_off} of {len(hourly)}")

    full_days = int((daily["operating_hours"] == 24).sum())
    zero_days = int((daily["operating_hours"] == 0).sum())
    partial_days = int(((daily["operating_hours"] > 0) & (daily["operating_hours"] < 24)).sum())
    log(lines, f"[bike_days] days with 24 operating hours: {full_days}")
    log(lines, f"[bike_days] days with 0 operating hours: {zero_days}")
    log(lines, f"[bike_days] days with partial operating hours (1-23): {partial_days}")
    log(lines, f"[bike_days] recorded_hours always 24? {(daily['recorded_hours'] == 24).all()}")


def check_cross_consistency(hourly, daily, lines):
    rebuilt = hourly.groupby("date", as_index=False).agg(
        mean_temperature_c=("temperature_c", "mean"),
        rental_count=("rental_count", "sum"),
        recorded_hours=("hour", "size"),
        operating_hours=("is_operating", "sum"),
    )
    merged = daily.merge(rebuilt, on="date", suffixes=("_provided", "_rebuilt"))

    rental_diff = (merged["rental_count_provided"] - merged["rental_count_rebuilt"]).abs()
    temp_diff = (merged["mean_temperature_c_provided"] - merged["mean_temperature_c_rebuilt"]).abs()

    log(lines, f"[cross-check] days compared: {len(merged)} (expected 365)")
    log(lines, f"[cross-check] max |rental_count difference|: {rental_diff.max()}")
    log(lines, f"[cross-check] max |mean_temperature_c difference|: {temp_diff.max():.10f}")
    ok = rental_diff.max() == 0 and temp_diff.max() < 1e-9
    log(lines, f"[cross-check] bike_days.csv matches an independent rebuild from "
                f"bike_hours.csv: {'YES' if ok else 'NO - INVESTIGATE'}")


def main():
    lines = []
    log(lines, "=== Data checks: Seoul bikes v1 (Neps file 111) ===\n")

    hourly = pd.read_csv(RAW_DIR / "bike_hours.csv")
    daily = pd.read_csv(RAW_DIR / "bike_days.csv")

    log(lines, f"bike_hours.csv: {hourly.shape[0]} rows, {hourly.shape[1]} columns")
    log(lines, f"bike_days.csv: {daily.shape[0]} rows, {daily.shape[1]} columns\n")

    check_columns(hourly, HOURLY_COLS, "bike_hours", lines)
    check_columns(daily, DAILY_COLS, "bike_days", lines)
    log(lines, "")

    check_missing(hourly, "bike_hours", lines)
    check_missing(daily, "bike_days", lines)
    log(lines, "")

    check_key_uniqueness(hourly, ["date", "hour"], "bike_hours", lines)
    check_key_uniqueness(daily, ["date"], "bike_days", lines)
    log(lines, "")

    check_ranges(hourly, lines)
    log(lines, "")

    check_operating_split(hourly, daily, lines)
    log(lines, "")

    check_cross_consistency(hourly, daily, lines)

    out_path = OUT_DIR / "data_checks.txt"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nLog written to {out_path}")


if __name__ == "__main__":
    sys.exit(main())
