# 🔴 Nigeria Kidnapping & Abduction Analysis
### Boko Haram / ISWAP Operations · 2013–2024

> **Real data. Zero synthetic values.**  
> Built from a publicly documented conflict registry sourced directly from ACLED-corroborated press records.

---

## Dataset

| Field | Detail |
|-------|--------|
| **Primary source** | Fredaekaraefod/Nigeria-Insurgency-Fatality-Records (GitHub) |
| **Original data origin** | Armed Conflict Location & Event Data Project (ACLED) press-sourcing methodology |
| **Format** | SQLite database (incidents.db) |
| **Coverage** | 831 total conflict incidents · Nigeria · 2009–2026 |
| **Kidnapping/abduction subset** | 49 events extracted for this analysis |
| **Verification** | All events marked "Confirmed" or "Publicly Documented" with primary source links |
| **Population data** | World Bank / datasets/population (CC BY 4.0) |

---

## Project Structure

```
nigeria_kidnapping/
├── data/
│   ├── incidents.db              # Raw SQLite (282 KB) — downloaded from GitHub
│   ├── boko_haram_raw.csv        # All 831 incidents as CSV
│   ├── all_incidents_clean.csv   # Cleaned full dataset
│   ├── kidnapping_clean.csv      # 49 kidnapping/abduction events only
│   └── nigeria_population.csv    # World Bank national population 2010–2024
├── src/
│   ├── 01_clean.py               # Download → clean → filter
│   ├── 02_analysis.py            # State-level metrics, per-capita rates, peaks
│   ├── 03_charts.py              # 5 publication-quality charts
│   └── analysis_helpers.py       # Shared data loader
├── charts/
│   ├── 01_yearly_trend.png
│   ├── 02_by_state.png
│   ├── 03_severity.png
│   ├── 04_cumulative.png
│   └── 05_heatmap.png
├── content.md
├── README.md
└── requirements.txt
```

---

## Quickstart

```bash
pip install -r requirements.txt
python src/01_clean.py      # Download + clean
python src/02_analysis.py   # Print all metrics
python src/03_charts.py     # Generate 5 charts
```

---

## Key Findings

### 1 · Borno State accounts for 49% of all documented kidnapping events
Borno recorded 24 of 49 events and 793 of 929 total fatalities. Per-capita rate: 0.41 events per 100,000 — far ahead of every other state. Chart: 02_by_state.png

### 2 · Mass Abductions are 10× deadlier per event than raids
Mass Abductions average 153 fatalities per event vs 7.9 for Kidnapping/Raid. The two Mass Abduction events alone account for 33% of all fatalities. Chart: 03_severity.png

### 3 · 2018 and 2023 were twin peak years — for different actors
2018: ISWAP targeting aid workers along highways (9 events).
2023: Boko Haram resurgence attacking farming communities (9 events). Chart: 01_yearly_trend.png

### 4 · School abductions are a distinct, escalating tactic
Four documented mass school abductions: Chibok 2014 (276 girls), Dapchi 2018 (110 girls), Zamfara 2021 (317 girls), Kaduna 2024 (100+ children). ~800 abductees from schools alone. Chart: 04_cumulative.png

### 5 · No seasonal pattern — kidnappings occur year-round
Unlike harvest-season insurgency patterns, Boko Haram/ISWAP kidnappings show no monthly clustering. Chart: 05_heatmap.png

---

## Incidents by State (2013–2024)

| State    | Events | Fatalities | Population (2022) | Events per 100k |
|----------|--------|-----------|-------------------|-----------------|
| Borno    | 24     | 793       | 5,856,788         | 0.41            |
| Yobe     | 2      | 0         | 3,294,137         | 0.06            |
| Kaduna   | 2      | 14        | 9,013,409         | 0.02            |
| Adamawa  | 1      | 0         | 4,249,916         | 0.02            |
| Bauchi   | 1      | 1         | 6,537,314         | 0.02            |
| Zamfara  | 1      | 0         | 5,282,660         | 0.02            |

18 additional events coded as "Cross-border/Unknown" (Borno/Cameroon border area).

---

## Data Limitations

- Scope: Boko Haram/ISWAP only. Northwest banditry (Zamfara, Katsina, Kebbi, Sokoto) is underrepresented.
- 37% of events had no confirmed Nigerian state — coded as "Cross-border/Unknown" rather than guessed.
- For full ACLED access: register free at acleddata.com/register

---

## Citation

Fredaekaraefod (2024). Nigeria-Insurgency-Fatality-Records.
https://github.com/Fredaekaraefod/Nigeria-Insurgency-Fatality-Records

World Bank (2024). Population, total — Nigeria. datasets/population. CC BY 4.0.

Raleigh, C. et al. (2010). Introducing ACLED. Journal of Peace Research, 47(5).
