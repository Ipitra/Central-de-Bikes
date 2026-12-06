# Seoul bikes, version 1

Source: Seoul Bike Sharing Demand [Dataset]. (2020). UCI Machine Learning Repository.
https://doi.org/10.24432/C5F62R
https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand

Licensed under Creative Commons Attribution 4.0 International:
https://creativecommons.org/licenses/by/4.0/
This is a Neps Academy preparation of the source, not an endorsement by its contributors.

## Files and transformations

- SeoulBikeData.csv: unchanged original bytes (Latin-1). The actual dates use day/month/year.
- bike_hours.csv: every original hourly observation, English snake_case columns, UTF-8 and ISO dates. An is_operating boolean was added from Functioning Day == Yes.
- bike_days.csv: one row per date. Temperature is the arithmetic mean of that day's 24 hourly measurements; rental_count sums the day's 24 hourly rental counts.
- manifest.json: provenance, transformations and SHA-256 hashes.
- requirements.txt: tested library versions for the lesson.

The data cover 2017-12-01 through 2018-11-30, with 8760 hourly records and 365 days. No observations have been removed or fabricated. There are 352 days with 24 operating hours, 12 with zero, and one with 17. The lesson selects the 352 full-operation days explicitly, without modifying the download.

A rental count is not the number of different users, concurrent rentals or bicycles needed in the fleet. No station-level geography is provided. These historical observations alone do not establish causal effects or validate future predictions.

## Daily dictionary

| Column | Meaning |
| :--- | :--- |
| date | Day identifier, YYYY-MM-DD; unique in this table. |
| mean_temperature_c | Arithmetic mean of the 24 hourly air-temperature readings, degrees Celsius; not rounded during aggregation. |
| rental_count | Sum of the 24 hourly counts of rented bikes. |
| recorded_hours | Number of hourly records, always 24 in this version. |
| operating_hours | Number of hourly records marked Yes in the source's Functioning Day column. |

## Hourly dictionary

One row identifies a date and hour (0 through 23) in the source's local calendar. The files do not add timezone conversions.

| Column | Meaning |
| :--- | :--- |
| date | Calendar date, YYYY-MM-DD. |
| hour | Hour of the day, 0 through 23. |
| rental_count | Count of bikes rented during this hour. |
| temperature_c | Air temperature, degrees Celsius. |
| humidity_pct | Relative humidity, percent. |
| wind_speed_m_s | Wind speed, metres per second. |
| visibility_10m | Visibility in units of 10 metres. |
| dew_point_c | Dew-point temperature, degrees Celsius. |
| solar_radiation_mj_m2 | Solar radiation, MJ per square metre, as supplied. |
| rainfall_mm | Rainfall, millimetres, as supplied; not a precomputed daily total. |
| snowfall_cm | Snowfall, centimetres, as supplied; not a precomputed daily total. |
| season | Winter, Spring, Summer or Autumn, as supplied. |
| holiday | Holiday or No Holiday, as supplied. |
| functioning | Yes or No, original operational marker. |
| is_operating | True when functioning is Yes, otherwise False. |

Do not silently interpret every weather column as an additive hourly quantity. The daily package aggregates only temperature and rental counts as specified above. Monthly/yearly groups must retain the year. Daily and hourly rows are alternative resolutions of the same observations, not independent records to concatenate.

## Reproducing the daily table

Install the dependencies in an activated virtual environment with:

```bash
python -m pip install -r requirements.txt
```

The daily conversion is:

```python
import pandas as pd

hourly = pd.read_csv("bike_hours.csv")
daily = hourly.groupby("date", as_index=False).agg(
    mean_temperature_c=("temperature_c", "mean"),
    rental_count=("rental_count", "sum"),
    recorded_hours=("hour", "size"),
    operating_hours=("is_operating", "sum"),
)
daily.to_csv("rebuilt_bike_days.csv", index=False)
```

CSV does not preserve types; date remains a string until explicitly parsed. Keep original inputs separate from generated outputs.
