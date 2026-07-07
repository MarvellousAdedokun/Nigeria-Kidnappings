"""
01_clean.py
-----------
Cleans the Boko Haram Conflict Registry and extracts kidnapping/abduction events.

Source : Fredaekaraefod/Nigeria-Insurgency-Fatality-Records (GitHub, public)
         SQLite database: incidents.db
License: Public repository, MIT-style
"""

import sqlite3
import pandas as pd
import urllib.request
import io
from pathlib import Path

RAW_DB  = Path(__file__).parent.parent / "data" / "boko_haram_raw.csv"
OUT_ALL = Path(__file__).parent.parent / "data" / "all_incidents_clean.csv"
OUT_KID = Path(__file__).parent.parent / "data" / "kidnapping_clean.csv"
OUT_POP = Path(__file__).parent.parent / "data" / "nigeria_population.csv"
DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ── Download ──────────────────────────────────────────────────────────────────
def download_raw() -> pd.DataFrame:
    db_path = DATA_DIR / "incidents.db"
    if not db_path.exists():
        print("Downloading incidents.db from GitHub…")
        url = ("https://raw.githubusercontent.com/"
               "Fredaekaraefod/Nigeria-Insurgency-Fatality-Records/main/incidents.db")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        db_path.write_bytes(data)
        print(f"  ✓  {len(data):,} bytes saved")
    conn = sqlite3.connect(db_path)
    df = pd.read_sql("SELECT * FROM incidents", conn)
    conn.close()
    return df


def download_population() -> pd.DataFrame:
    url = "https://raw.githubusercontent.com/datasets/population/master/data/population.csv"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=15).read()
    pop = pd.read_csv(io.BytesIO(raw))
    nga = pop[(pop["Country Code"] == "NGA") & pop["Year"].between(2010, 2024)][
        ["Year", "Value"]
    ].rename(columns={"Value": "population"})
    return nga.reset_index(drop=True)


# ── State resolver ────────────────────────────────────────────────────────────
STATE_KEYWORDS = {
    "Borno":   ["Borno","Maiduguri","Chibok","Mafa","Damboa","Gubio","Gwoza",
                "Damaturu","Balumri","Auno","Gumsuri","Bama","Ngamma"],
    "Yobe":    ["Yobe","Dapchi","Geidam","Damaturu","Potiskum"],
    "Zamfara": ["Zamfara"],
    "Katsina": ["Katsina"],
    "Kaduna":  ["Kaduna","Kuguira","Chikun","Kurumi","Birnin Gwari"],
    "Adamawa": ["Adamawa","Madagali","Mubi"],
    "Niger":   ["Niger State","Minna","in Niger"],
    "Bauchi":  ["Bauchi","Dutsen Tanshi"],
    "Kano":    ["Kano","Wudil"],
    "Plateau": ["Plateau","Jos"],
    "Taraba":  ["Taraba"],
    "Gombe":   ["Gombe"],
}


def resolve_state(row: pd.Series) -> str:
    raw = str(row["State"])
    if raw == "Unknown":
        summary = str(row.get("Summary", "")) + " " + str(row.get("Location", ""))
        for state, kws in STATE_KEYWORDS.items():
            if any(k.lower() in summary.lower() for k in kws):
                return state
        return "Cross-border/Unknown"
    if "/" in raw:
        return raw.split("/")[0].strip()
    return raw


# ── Clean ─────────────────────────────────────────────────────────────────────
def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Fatalities"] = pd.to_numeric(df["Fatalities"], errors="coerce").fillna(0).astype(int)
    df["State_clean"] = df.apply(resolve_state, axis=1)
    df["is_kidnapping"] = df["Attack type"].str.contains(
        "Kidnap|Abduct", case=False, na=False
    )
    return df


def extract_kidnapping(df: pd.DataFrame) -> pd.DataFrame:
    kid = df[df["is_kidnapping"]].copy()
    # Extract abductee counts from Summary where possible
    import re
    def parse_abducted(s):
        patterns = [
            r"(\d+)\s+(?:school)?girls? (?:were |were abducted|kidnapped|abducted)",
            r"abduct(?:ed|ing)\s+(\d+)",
            r"kidnap(?:ped|ping)\s+(\d+)",
            r"(\d+)\s+(?:people|women|children|civilians|persons|others)\s+(?:were |were kidnapped|abducted|kidnapped)",
            r"(\d+)\s+abduct",
        ]
        for p in patterns:
            m = re.search(p, str(s), re.IGNORECASE)
            if m:
                return int(m.group(1))
        # Special well-known cases
        if "276" in str(s) or "Chibok" in str(s):
            return 276
        if "110" in str(s) and "Dapchi" in str(s):
            return 110
        if "317" in str(s) and "Zamfara" in str(s):
            return 317
        if "100" in str(s) and "Kuguira" in str(s):
            return 100
        if "49 women" in str(s):
            return 49
        return None

    kid["abducted_estimate"] = kid["Summary"].apply(parse_abducted)
    return kid.reset_index(drop=True)


if __name__ == "__main__":
    print("=== Step 1: Download ===")
    raw = download_raw()
    print(f"Raw dataset: {len(raw):,} rows")
    raw.to_csv(RAW_DB, index=False)

    print("\n=== Step 2: Clean ===")
    clean_df = clean(raw)
    clean_df.to_csv(OUT_ALL, index=False)
    print(f"All incidents: {len(clean_df):,} rows")

    print("\n=== Step 3: Extract kidnapping events ===")
    kid = extract_kidnapping(clean_df)
    kid.to_csv(OUT_KID, index=False)
    print(f"Kidnapping/abduction events: {len(kid)}")
    print(f"Total fatalities in these events: {kid['Fatalities'].sum():,}")
    print(f"Year range: {kid['Year'].min()} – {kid['Year'].max()}")
    print(f"\nBy state:\n{kid['State_clean'].value_counts().to_string()}")

    print("\n=== Step 4: Population data ===")
    pop = download_population()
    pop.to_csv(OUT_POP, index=False)
    print(pop.to_string(index=False))
