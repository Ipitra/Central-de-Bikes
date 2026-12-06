"""
analysis.py

Answers three questions about the Seoul bikes v1 package (Neps file 111;
original source: Seoul Bike Sharing Demand, UCI Machine Learning
Repository, CC BY 4.0). Reads only from data/raw/ and writes summary
tables (CSV) and charts (PNG) to outputs/. Run check_data.py first to
validate the inputs.

Q1: How does the hourly distribution of rentals change across seasons?
    Table: bike_hours.csv. Filter: is_operating == True (295 non-operating
    hours excluded, since an hour with the service off cannot be compared
    to an hour with it running). Unit of analysis: hour of day. Measure:
    mean rental_count per (season, hour), averaged over all operating days
    that fall in that season.

Q2: Is the average daily rental count different between Holiday and No
    Holiday days?
    Table: rebuilt from bike_hours.csv (date, daily rental total, and the
    day's holiday flag, which is constant within a day). Filter: only the
    352 days with all 24 hours operating, so every compared day offers the
    same availability; the 12 zero-operation days and the 1 partial day
    (17 operating hours) are excluded and counted. Unit: day. Measure:
    mean and median of the day's total rental_count, compared between the
    two holiday groups (very unequal group sizes: comparison uses group
    means, not sums).

Q3: What relationship appears between mean daily temperature and daily
    rental counts?
    Table: bike_days.csv. Filter: same 352 full-operation days as Q2, for
    the same reason. Unit: day. Measure: Pearson correlation between
    mean_temperature_c and rental_count, plus a scatter plot. An optional
    least-squares line is drawn as a visual aid only (see report.md for
    why it is not a predictive model).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
OUT_DIR = Path(__file__).resolve().parent.parent / "outputs"
OUT_DIR.mkdir(exist_ok=True)

SEASON_ORDER = ["Winter", "Spring", "Summer", "Autumn"]


def load_data():
    hourly = pd.read_csv(RAW_DIR / "bike_hours.csv")
    daily = pd.read_csv(RAW_DIR / "bike_days.csv")
    return hourly, daily


def build_daily_with_holiday(hourly):
    """Day-level table rebuilt from bike_hours.csv, adding the (per-day
    constant) holiday flag and operating_hours, so Q2 can group by
    holiday without touching the provided bike_days.csv."""
    holiday_per_day = hourly.groupby("date")["holiday"].nunique()
    assert (holiday_per_day == 1).all(), "holiday flag is not constant within a day"

    daily = hourly.groupby("date", as_index=False).agg(
        rental_count=("rental_count", "sum"),
        operating_hours=("is_operating", "sum"),
        holiday=("holiday", "first"),
    )
    return daily


def question1(hourly):
    operating = hourly[hourly["is_operating"]]
    excluded = len(hourly) - len(operating)

    summary = (
        operating.groupby(["season", "hour"], as_index=False)["rental_count"]
        .mean()
        .rename(columns={"rental_count": "mean_rental_count"})
    )
    summary["season"] = pd.Categorical(summary["season"], categories=SEASON_ORDER, ordered=True)
    summary = summary.sort_values(["season", "hour"])
    summary.to_csv(OUT_DIR / "q1_hourly_by_season.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5))
    for season in SEASON_ORDER:
        s = summary[summary["season"] == season]
        ax.plot(s["hour"], s["mean_rental_count"], marker="o", markersize=3, label=season)
    ax.set_xlabel("Hour of day (0-23)")
    ax.set_ylabel("Mean rental count (bikes/hour)")
    ax.set_title("Mean hourly rentals by season\n(operating hours only, Seoul, Dec 2017 - Nov 2018)")
    ax.set_xticks(range(0, 24, 2))
    ax.legend(title="Season")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "q1_hourly_by_season.png", dpi=150)
    plt.close(fig)

    print(f"[Q1] operating hourly rows used: {len(operating)} "
          f"(excluded {excluded} non-operating hourly rows)")
    return summary


def question2(hourly):
    daily = build_daily_with_holiday(hourly)
    full_days = daily[daily["operating_hours"] == 24].copy()
    excluded = len(daily) - len(full_days)

    summary = full_days.groupby("holiday")["rental_count"].agg(
        n="count", mean="mean", median="median", std="std", min="min", max="max"
    ).reset_index()
    summary.to_csv(OUT_DIR / "q2_holiday_vs_no_holiday.csv", index=False)

    fig, ax = plt.subplots(figsize=(6, 5))
    x = np.arange(len(summary))
    means = summary["mean"].values
    sems = (summary["std"] / np.sqrt(summary["n"])).values  # standard error of the mean
    ax.bar(x, means, yerr=sems, capsize=6, color=["#4C72B0", "#DD8452"])
    ax.set_xticks(x)
    ax.set_xticklabels(summary["holiday"])
    ax.set_ylabel("Mean total rentals per day (bikes/day)")
    ax.set_title("Daily rentals: Holiday vs No Holiday\n"
                  f"(full 24-hour operating days only, n={summary['n'].sum()}; error bars = SEM)")
    for i, row in summary.iterrows():
        ax.text(i, row["mean"] + sems[i] + 50, f"n={int(row['n'])}", ha="center")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "q2_holiday_vs_no_holiday.png", dpi=150)
    plt.close(fig)

    print(f"[Q2] full-operation days used: {len(full_days)} "
          f"(excluded {excluded} days with partial or zero operating hours)")
    return summary


def question3(daily_provided, hourly):
    # operating_hours is not in bike_days.csv's field list highlighted for
    # "getting started", but it IS one of its columns per the dictionary;
    # reuse it directly here rather than rebuilding, since bike_days.csv is
    # the natural table for a daily temperature-vs-rentals question.
    full_days = daily_provided[daily_provided["operating_hours"] == 24].copy()
    excluded = len(daily_provided) - len(full_days)

    corr = full_days["mean_temperature_c"].corr(full_days["rental_count"])
    slope, intercept = np.polyfit(full_days["mean_temperature_c"], full_days["rental_count"], 1)

    summary = pd.DataFrame([{
        "n_days": len(full_days),
        "pearson_correlation": corr,
        "ols_slope_rentals_per_degree_c": slope,
        "ols_intercept": intercept,
    }])
    summary.to_csv(OUT_DIR / "q3_temperature_vs_rentals.csv", index=False)

    fig, ax = plt.subplots(figsize=(7, 5.5))
    ax.scatter(full_days["mean_temperature_c"], full_days["rental_count"],
               alpha=0.5, s=18, color="#4C72B0")
    x_line = np.linspace(full_days["mean_temperature_c"].min(),
                          full_days["mean_temperature_c"].max(), 100)
    ax.plot(x_line, slope * x_line + intercept, color="#C44E52",
            label=f"Least-squares line (visual aid only)\nr = {corr:.2f}")
    ax.set_xlabel("Mean daily temperature (degrees Celsius)")
    ax.set_ylabel("Total rentals per day (bikes/day)")
    ax.set_title("Daily rentals vs. mean daily temperature\n"
                  f"(full 24-hour operating days only, n={len(full_days)})")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "q3_temperature_vs_rentals.png", dpi=150)
    plt.close(fig)

    print(f"[Q3] full-operation days used: {len(full_days)} "
          f"(excluded {excluded} days with partial or zero operating hours)")
    return summary


def main():
    hourly, daily = load_data()

    print("=== Question 1: hourly rentals by season ===")
    question1(hourly)
    print()

    print("=== Question 2: holiday vs no-holiday daily rentals ===")
    question2(hourly)
    print()

    print("=== Question 3: temperature vs daily rentals ===")
    question3(daily, hourly)
    print()

    print(f"All summary CSVs and charts written to {OUT_DIR}")


if __name__ == "__main__":
    sys.exit(main())
