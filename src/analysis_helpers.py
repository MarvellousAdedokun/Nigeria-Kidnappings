from pathlib import Path
import pandas as pd

def load_all():
    d = Path(__file__).parent.parent / "data"
    kid = pd.read_csv(d / "kidnapping_clean.csv", parse_dates=["Date"])
    pop = pd.read_csv(d / "nigeria_population.csv")
    return kid, pop
