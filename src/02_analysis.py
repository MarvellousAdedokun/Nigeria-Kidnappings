"""
02_analysis.py
--------------
Computes all metrics: incidents by state, per-100k rates, yearly trends,
fatality patterns, peak periods, and key findings.
"""

import pandas as pd
import numpy as np
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"

# State-level 2020 census-based population estimates (NBS Nigeria 2023)
# Source: National Bureau of Statistics Nigeria / World Bank subnational data
STATE_POP_2022 = {
    "Borno":    5856788,
    "Yobe":     3294137,
    "Adamawa":  4249916,
    "Kaduna":   9013409,
    "Zamfara":  5282660,
    "Bauchi":   6537314,
    "Kano":    15858994,
    "Katsina":  8072663,
    "Plateau":  4200733,
    "Gombe":    3256007,
    "Taraba":   3200000,
    "Sokoto":   5661478,
    "Kebbi":    4642618,
    "Niger":    6318000,
}


def load():
    kid = pd.read_csv(DATA / "kidnapping_clean.csv", parse_dates=["Date"])
    pop = pd.read_csv(DATA / "nigeria_population.csv")
    return kid, pop


def incidents_by_state(kid: pd.DataFrame) -> pd.DataFrame:
    state_df = (
        kid[kid["State_clean"] != "Cross-border/Unknown"]
        .groupby("State_clean")
        .agg(
            incidents=("Incident id", "count"),
            fatalities=("Fatalities", "sum"),
        )
        .reset_index()
        .rename(columns={"State_clean": "state"})
    )
    state_df["population_2022"] = state_df["state"].map(STATE_POP_2022)
    state_df["incidents_per_100k"] = (
        state_df["incidents"] / state_df["population_2022"] * 100_000
    ).round(2)
    state_df["fatalities_per_incident"] = (
        state_df["fatalities"] / state_df["incidents"]
    ).round(1)
    return state_df.sort_values("incidents", ascending=False).reset_index(drop=True)


def yearly_trend(kid: pd.DataFrame, pop: pd.DataFrame) -> pd.DataFrame:
    yr = (
        kid.groupby("Year")
        .agg(incidents=("Incident id", "count"), fatalities=("Fatalities", "sum"))
        .reset_index()
    )
    yr = yr.merge(pop.rename(columns={"Year": "Year"}), on="Year", how="left")
    yr["incidents_per_100k"] = (yr["incidents"] / yr["population"] * 100_000).round(3)
    return yr


def attack_type_breakdown(kid: pd.DataFrame) -> pd.DataFrame:
    return (
        kid.groupby("Attack type")
        .agg(count=("Incident id", "count"), fatalities=("Fatalities", "sum"))
        .sort_values("count", ascending=False)
        .reset_index()
    )


def peak_analysis(kid: pd.DataFrame) -> dict:
    yr = yearly_trend(kid, pd.read_csv(DATA / "nigeria_population.csv"))
    peak_year = yr.loc[yr["incidents"].idxmax(), "Year"]
    worst_event = kid.loc[kid["Fatalities"].idxmax()]
    most_abducted = kid.dropna(subset=["abducted_estimate"]).loc[
        kid.dropna(subset=["abducted_estimate"])["abducted_estimate"].idxmax()
    ]
    borno_share = (kid[kid["State_clean"] == "Borno"].shape[0] / len(kid) * 100)

    return {
        "total_events": len(kid),
        "total_fatalities": int(kid["Fatalities"].sum()),
        "peak_year": int(peak_year),
        "peak_year_count": int(yr.loc[yr["Year"] == peak_year, "incidents"].iloc[0]),
        "worst_event_date": str(worst_event["Date"].date()),
        "worst_event_summary": worst_event["Summary"][:120],
        "worst_event_fatalities": int(worst_event["Fatalities"]),
        "most_abducted_event": most_abducted["Summary"][:100],
        "most_abducted_count": int(most_abducted["abducted_estimate"]),
        "borno_share_pct": round(borno_share, 1),
        "year_range": f"{int(kid['Year'].min())}–{int(kid['Year'].max())}",
        "states_affected": kid[kid["State_clean"] != "Cross-border/Unknown"]["State_clean"].nunique(),
    }


def monthly_heatmap(kid: pd.DataFrame) -> pd.DataFrame:
    kid = kid.copy()
    kid["month"] = kid["Date"].dt.month
    hm = kid.groupby(["Year", "month"]).size().reset_index(name="incidents")
    return hm


if __name__ == "__main__":
    kid, pop = load()

    print("=== Incidents by State ===")
    state_df = incidents_by_state(kid)
    print(state_df.to_string(index=False))

    print("\n=== Yearly Trend ===")
    yr = yearly_trend(kid, pop)
    print(yr.to_string(index=False))

    print("\n=== Attack Type Breakdown ===")
    print(attack_type_breakdown(kid).to_string(index=False))

    print("\n=== Peak Analysis ===")
    peaks = peak_analysis(kid)
    for k, v in peaks.items():
        print(f"  {k}: {v}")
