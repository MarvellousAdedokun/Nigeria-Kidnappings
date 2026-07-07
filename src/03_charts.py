"""
03_charts.py
------------
Generates 5 publication-quality charts on Nigeria kidnapping/abduction events.
Dark editorial aesthetic — clear, stark, data-forward.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mtick
import matplotlib.gridspec as gridspec
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from analysis_helpers import load_all

CHARTS = Path(__file__).parent.parent / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

# ── Palette: stark editorial / forensic dark ──────────────────────────────────
BG      = "#0a0e14"
PANEL   = "#111822"
CARD    = "#16202e"
RED     = "#e63c3c"
AMBER   = "#f0a500"
TEAL    = "#2dd4bf"
BLUE    = "#4a9eff"
MUTED   = "#6b7f96"
TEXT    = "#dce8f5"
SUBTLE  = "#2a3a4e"
GRID    = "#1e2d3e"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor":   PANEL,
    "axes.edgecolor":   GRID,
    "axes.labelcolor":  MUTED,
    "axes.titlepad":    14,
    "xtick.color":      MUTED,
    "ytick.color":      MUTED,
    "xtick.labelsize":  9,
    "ytick.labelsize":  9,
    "grid.color":       GRID,
    "grid.linewidth":   0.5,
    "text.color":       TEXT,
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right": False,
})


def _ax_clean(ax):
    ax.set_facecolor(PANEL)
    ax.spines["bottom"].set_color(GRID)
    ax.spines["left"].set_color(GRID)
    ax.tick_params(axis="both", length=3, color=GRID)


def _title_block(fig, title, subtitle):
    fig.text(0.04, 0.97, title, fontsize=15, fontweight="bold",
             color=TEXT, va="top", ha="left")
    fig.text(0.04, 0.93, subtitle, fontsize=9.5,
             color=MUTED, va="top", ha="left")


def _save(name):
    p = CHARTS / name
    plt.savefig(p, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close("all")
    print(f"  ✓  {p.name}")


# ── Chart 1: Yearly trend — incidents + fatalities ────────────────────────────
def chart_yearly_trend(kid, pop):
    yr = (
        kid.groupby("Year")
        .agg(incidents=("Incident id", "count"), fatalities=("Fatalities", "sum"))
        .reset_index()
    )
    yr = yr.merge(pop, on="Year", how="left")

    fig, ax1 = plt.subplots(figsize=(13, 6))
    fig.patch.set_facecolor(BG)
    _ax_clean(ax1)

    # Bar: incidents
    bar_colors = [RED if y in (2018, 2023) else BLUE for y in yr["Year"]]
    bars = ax1.bar(yr["Year"], yr["incidents"], color=bar_colors,
                   alpha=0.85, width=0.6, zorder=3, label="Kidnapping events")
    ax1.set_ylabel("Kidnapping/Abduction Events", fontsize=10, color=MUTED)
    ax1.set_xlabel("")
    ax1.yaxis.grid(True, alpha=0.3, zorder=0)
    ax1.set_axisbelow(True)

    # Line: fatalities on second axis
    ax2 = ax1.twinx()
    ax2.set_facecolor(PANEL)
    ax2.plot(yr["Year"], yr["fatalities"], color=AMBER,
             lw=2.5, marker="o", markersize=6, zorder=4, label="Fatalities")
    ax2.set_ylabel("Fatalities in Kidnap Events", fontsize=10, color=AMBER)
    ax2.tick_params(axis="y", colors=AMBER, labelsize=9)
    ax2.spines["right"].set_color(AMBER)
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["bottom"].set_visible(False)

    # Annotate peak years
    for _, row in yr.iterrows():
        if row["incidents"] >= 8:
            ax1.text(row["Year"], row["incidents"] + 0.15,
                     str(int(row["incidents"])),
                     ha="center", va="bottom", fontsize=9, color=TEXT, fontweight="bold")

    # 2014 Chibok annotation
    chibok_yr = yr[yr["Year"] == 2014]
    if not chibok_yr.empty:
        ax2.annotate("2014 Chibok\nabductions",
                     xy=(2014, chibok_yr["fatalities"].iloc[0]),
                     xytext=(2015.2, 500),
                     fontsize=8, color=AMBER,
                     arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.2))

    ax1.set_xticks(yr["Year"])
    ax1.set_xticklabels(yr["Year"], rotation=0, fontsize=9)

    # Legend
    h1 = mpatches.Patch(color=BLUE, label="Kidnapping events")
    h2 = mpatches.Patch(color=RED, label="Peak years (2018, 2023)")
    h3 = plt.Line2D([0], [0], color=AMBER, lw=2, marker="o", markersize=5, label="Fatalities")
    ax1.legend(handles=[h1, h2, h3], facecolor=CARD, edgecolor=GRID,
               labelcolor=TEXT, fontsize=9, loc="upper left")

    _title_block(fig,
        "Boko Haram Kidnapping & Abduction Events in Nigeria, 2013–2024",
        "Source: Boko Haram Conflict Registry (Fredaekaraefod/GitHub) · 49 documented events")
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    _save("01_yearly_trend.png")


# ── Chart 2: Incidents by state — bar + per-100k ─────────────────────────────
def chart_by_state(kid):
    STATE_POP = {
        "Borno": 5856788, "Yobe": 3294137, "Adamawa": 4249916,
        "Kaduna": 9013409, "Zamfara": 5282660, "Bauchi": 6537314,
    }
    state_df = (
        kid[kid["State_clean"] != "Cross-border/Unknown"]
        .groupby("State_clean")
        .agg(incidents=("Incident id", "count"), fatalities=("Fatalities", "sum"))
        .reset_index()
    )
    state_df["pop"] = state_df["State_clean"].map(STATE_POP)
    state_df["per_100k"] = (state_df["incidents"] / state_df["pop"] * 100_000).round(2)
    state_df = state_df.sort_values("incidents", ascending=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor(BG)

    # Left: raw incidents
    ax = axes[0]
    _ax_clean(ax)
    colors = [RED if s == "Borno" else BLUE for s in state_df["State_clean"]]
    bars = ax.barh(state_df["State_clean"], state_df["incidents"],
                   color=colors, height=0.6, alpha=0.9)
    ax.set_xlabel("Total Kidnapping Events (2013–2024)", fontsize=10)
    ax.set_title("Events by State (Absolute)", fontsize=11, color=TEXT, fontweight="bold")
    ax.xaxis.grid(True, alpha=0.3)
    for bar, val in zip(bars, state_df["incidents"]):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                str(int(val)), va="center", fontsize=9, color=TEXT)
    ax.set_yticklabels(state_df["State_clean"], color=TEXT, fontsize=10)

    # Right: per 100k
    ax2 = axes[1]
    _ax_clean(ax2)
    colors2 = [RED if s == "Borno" else TEAL for s in state_df["State_clean"]]
    bars2 = ax2.barh(state_df["State_clean"], state_df["per_100k"],
                     color=colors2, height=0.6, alpha=0.9)
    ax2.set_xlabel("Kidnapping Events per 100,000 Population", fontsize=10)
    ax2.set_title("Events per 100k Population (Risk Rate)", fontsize=11, color=TEXT, fontweight="bold")
    ax2.xaxis.grid(True, alpha=0.3)
    for bar, val in zip(bars2, state_df["per_100k"]):
        ax2.text(bar.get_width() + 0.005, bar.get_y() + bar.get_height() / 2,
                 f"{val:.2f}", va="center", fontsize=9, color=TEXT)
    ax2.set_yticklabels(state_df["State_clean"], color=TEXT, fontsize=10)

    red_p  = mpatches.Patch(color=RED,  label="Borno (epicenter)")
    blue_p = mpatches.Patch(color=BLUE, label="Other states (absolute)")
    teal_p = mpatches.Patch(color=TEAL, label="Other states (rate)")
    axes[0].legend(handles=[red_p, blue_p], facecolor=CARD, edgecolor=GRID,
                   labelcolor=TEXT, fontsize=9)
    axes[1].legend(handles=[red_p, teal_p], facecolor=CARD, edgecolor=GRID,
                   labelcolor=TEXT, fontsize=9)

    _title_block(fig,
        "Kidnapping Events by Nigerian State — Absolute & Per-Capita",
        "Population estimates: NBS Nigeria 2022 / World Bank subnational data")
    plt.tight_layout(rect=[0, 0, 1, 0.91])
    _save("02_by_state.png")


# ── Chart 3: Fatality severity by event type ─────────────────────────────────
def chart_severity(kid):
    at = (
        kid.groupby("Attack type")
        .agg(events=("Incident id","count"), fatalities=("Fatalities","sum"))
        .reset_index()
        .sort_values("fatalities", ascending=True)
    )
    at["avg_fat"] = (at["fatalities"] / at["events"]).round(1)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor(BG)

    for ax in axes:
        _ax_clean(ax)

    # Left: total fatalities per type
    cmap_colors = [RED if v > 200 else AMBER if v > 50 else BLUE for v in at["fatalities"]]
    axes[0].barh(at["Attack type"], at["fatalities"], color=cmap_colors, height=0.5, alpha=0.9)
    axes[0].set_xlabel("Total Fatalities", fontsize=10)
    axes[0].set_title("Total Fatalities by Event Type", fontsize=11, color=TEXT, fontweight="bold")
    axes[0].xaxis.grid(True, alpha=0.3)
    axes[0].set_yticklabels(at["Attack type"], color=TEXT, fontsize=9)
    for val, y_pos in zip(at["fatalities"], range(len(at))):
        axes[0].text(val + 4, y_pos, str(int(val)), va="center", fontsize=8.5, color=TEXT)

    # Right: avg fatalities per event
    colors2 = [RED if v > 100 else AMBER if v > 30 else TEAL for v in at["avg_fat"]]
    bars2 = axes[1].barh(at["Attack type"], at["avg_fat"], color=colors2, height=0.5, alpha=0.9)
    axes[1].set_xlabel("Avg Fatalities per Event", fontsize=10)
    axes[1].set_title("Lethality per Event by Type", fontsize=11, color=TEXT, fontweight="bold")
    axes[1].xaxis.grid(True, alpha=0.3)
    axes[1].set_yticklabels(at["Attack type"], color=TEXT, fontsize=9)
    for val, y_pos in zip(at["avg_fat"], range(len(at))):
        axes[1].text(val + 1, y_pos, f"{val:.0f}", va="center", fontsize=8.5, color=TEXT)

    _title_block(fig,
        "Lethality of Kidnapping/Abduction Event Types in Nigeria",
        "Mass Abductions carry disproportionate fatalities — many abductees confirmed killed")
    plt.tight_layout(rect=[0, 0, 1, 0.91])
    _save("03_severity.png")


# ── Chart 4: Cumulative events + fatalities timeline ─────────────────────────
def chart_cumulative(kid):
    daily = kid[["Date", "Fatalities"]].copy().sort_values("Date")
    daily["event_count"] = 1
    daily = daily.set_index("Date").sort_index()

    # Monthly aggregation
    monthly = daily.resample("ME").sum().reset_index()
    monthly["cum_events"] = monthly["event_count"].cumsum()
    monthly["cum_fatalities"] = monthly["Fatalities"].cumsum()

    fig, ax1 = plt.subplots(figsize=(14, 6))
    fig.patch.set_facecolor(BG)
    _ax_clean(ax1)

    # Fill under cumulative events
    ax1.fill_between(monthly["Date"], monthly["cum_events"],
                     alpha=0.18, color=BLUE, zorder=1)
    ax1.plot(monthly["Date"], monthly["cum_events"],
             color=BLUE, lw=2.2, zorder=3, label="Cumulative events")
    ax1.set_ylabel("Cumulative Kidnapping Events", fontsize=10, color=BLUE)
    ax1.tick_params(axis="y", colors=BLUE)
    ax1.spines["left"].set_color(BLUE)

    ax2 = ax1.twinx()
    ax2.set_facecolor(PANEL)
    ax2.fill_between(monthly["Date"], monthly["cum_fatalities"],
                     alpha=0.15, color=RED, zorder=1)
    ax2.plot(monthly["Date"], monthly["cum_fatalities"],
             color=RED, lw=2.2, zorder=3, label="Cumulative fatalities")
    ax2.set_ylabel("Cumulative Fatalities", fontsize=10, color=RED)
    ax2.tick_params(axis="y", colors=RED)
    ax2.spines["right"].set_color(RED)
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["bottom"].set_visible(False)

    # Annotate landmark events
    milestones = [
        ("2014-04-14", "Chibok\nSchool"),
        ("2018-02-19", "Dapchi\nSchool"),
        ("2021-02-26", "Zamfara\nSchool"),
        ("2024-03-07", "Kaduna\nSchool"),
    ]
    max_fat = monthly["cum_fatalities"].max()
    for dstr, label in milestones:
        dt = pd.Timestamp(dstr)
        row = monthly[monthly["Date"] >= dt].head(1)
        if not row.empty:
            ax2.annotate(label,
                         xy=(row["Date"].iloc[0], row["cum_fatalities"].iloc[0]),
                         xytext=(20, 25), textcoords="offset points",
                         fontsize=7.5, color=AMBER,
                         arrowprops=dict(arrowstyle="->", color=AMBER, lw=0.9))

    ax1.xaxis.grid(True, alpha=0.25)
    ax1.yaxis.grid(True, alpha=0.25)

    h1 = plt.Line2D([0],[0], color=BLUE, lw=2, label="Cumulative events")
    h2 = plt.Line2D([0],[0], color=RED,  lw=2, label="Cumulative fatalities")
    ax1.legend(handles=[h1, h2], facecolor=CARD, edgecolor=GRID,
               labelcolor=TEXT, fontsize=9, loc="upper left")

    _title_block(fig,
        "Cumulative Escalation of Kidnapping Events & Fatalities Over Time",
        "Boko Haram / ISWAP operations · Nigeria · 2013–2024")
    plt.tight_layout(rect=[0, 0, 1, 0.91])
    _save("04_cumulative.png")


# ── Chart 5: Heatmap — incidents by year × month ─────────────────────────────
def chart_heatmap(kid):
    kid = kid.copy()
    kid["month"] = kid["Date"].dt.month
    kid["year"]  = kid["Date"].dt.year

    pivot = kid.pivot_table(index="year", columns="month",
                            values="Incident id", aggfunc="count", fill_value=0)
    # Ensure all 12 months present
    for m in range(1, 13):
        if m not in pivot.columns:
            pivot[m] = 0
    pivot = pivot[sorted(pivot.columns)]

    month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"]

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PANEL)

    cmap = LinearSegmentedColormap.from_list("heat", [PANEL, BLUE, AMBER, RED])
    im = ax.imshow(pivot.values, cmap=cmap, aspect="auto", vmin=0, vmax=3)

    ax.set_xticks(range(12))
    ax.set_xticklabels(month_labels, fontsize=10, color=TEXT)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index.astype(int), fontsize=10, color=TEXT)
    ax.tick_params(length=0)

    # Cell labels
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            val = pivot.values[i, j]
            if val > 0:
                ax.text(j, i, str(int(val)), ha="center", va="center",
                        fontsize=10, color=TEXT, fontweight="bold")

    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    cbar.set_label("Events per cell", color=MUTED, fontsize=8)
    cbar.ax.tick_params(colors=MUTED, labelsize=8)

    ax.set_title("Seasonality of Kidnapping Events — Year × Month",
                 fontsize=12, color=TEXT, fontweight="bold", pad=12)

    for spine in ax.spines.values():
        spine.set_visible(False)

    _title_block(fig,
        "When Do Abductions Happen? Monthly Pattern of Events (2013–2024)",
        "Cell = number of recorded kidnapping events · No clear seasonal pattern — events occur year-round")
    plt.tight_layout(rect=[0, 0, 1, 0.91])
    _save("05_heatmap.png")


# ── Helper ────────────────────────────────────────────────────────────────────
def _load_local():
    data_dir = Path(__file__).parent.parent / "data"
    kid = pd.read_csv(data_dir / "kidnapping_clean.csv", parse_dates=["Date"])
    pop = pd.read_csv(data_dir / "nigeria_population.csv")
    return kid, pop


if __name__ == "__main__":
    print("=== Generating Charts ===")
    kid, pop = _load_local()
    chart_yearly_trend(kid, pop)
    chart_by_state(kid)
    chart_severity(kid)
    chart_cumulative(kid)
    chart_heatmap(kid)
    print(f"\nAll 5 charts → {CHARTS}")
