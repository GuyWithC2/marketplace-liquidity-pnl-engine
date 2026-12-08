from pathlib import Path
import requests
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

INSIDE_AIRBNB_BCN_URL = "https://insideairbnb.com"
NYC_TLC_MONTHLY_URL = "https://cityofnewyork.us"

def download_open_benchmarks() -> dict:
    """Download real Inside Airbnb Barcelona & NYC TLC datasets to data/."""
    status = {}

    # 1. Inside Airbnb Barcelona
    bcn_path = DATA_DIR / "inside_airbnb_barcelona.csv"
    try:
        r = requests.get(INSIDE_AIRBNB_BCN_URL, timeout=30)
        r.raise_for_status()
        bcn_path.write_bytes(r.content)
        df_bcn = pd.read_csv(bcn_path)
        status["inside_airbnb_bcn"] = f"Downloaded {len(df_bcn):,} Barcelona listings"
    except Exception as e:
        status["inside_airbnb_bcn"] = f"Skipped/Offline ({e})"

    # 2. NYC TLC Monthly Industry Utilization Report
    tlc_path = DATA_DIR / "nyc_tlc_monthly_metrics.csv"
    try:
        r = requests.get(NYC_TLC_MONTHLY_URL, timeout=30)
        r.raise_for_status()
        tlc_path.write_bytes(r.content)
        df_tlc = pd.read_csv(tlc_path)
        status["nyc_tlc"] = f"Downloaded {len(df_tlc):,} TLC monthly records"
    except Exception as e:
        status["nyc_tlc"] = f"Skipped/Offline ({e})"

    return status

if __name__ == "__main__":
    print(download_open_benchmarks())