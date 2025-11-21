

import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]         # backend/
DATA_DIR = ROOT / "data"
SRC_XLSX = DATA_DIR / "Final_Dataset.xlsx"
OUT_CSV  = DATA_DIR / "final_dataset_clean.csv"

# Sub Colour NOT required anymore
REQUIRED_COLS = [
    "Wall Colour",
    "Room Type",
    "Curtain Style",
    "Budget",
    "Curtain Colour",
    "Curtain Design",
    "Curtain Fabric",
    "Furniture",
    "Reccomended curtain Image",
]

def fail(msg: str):
    print(f"[ERROR] {msg}")
    sys.exit(1)

def main():
    if not SRC_XLSX.exists():
        fail(f"Excel not found: {SRC_XLSX}")

    print(f"Reading: {SRC_XLSX}")
    try:
        df = pd.read_excel(SRC_XLSX, sheet_name=0, engine="openpyxl")
    except Exception as e:
        fail(f"Failed to read Excel: {e}")

    # --- DROP "Sub Colour" if it exists in the Excel ---
    if "Sub Colour" in df.columns:
        print("Info: 'Sub Colour' column found in Excel -> dropping it for the CSV output.")
        df = df.drop(columns=["Sub Colour"])

    # 1) Validate required columns (after drop)
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        fail(f"Missing required columns: {missing}\nFound columns: {list(df.columns)}")

    # 2) Trim whitespace in string columns
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].astype(str).str.strip()

    # 3) Replace NaN with empty string
    df = df.fillna("")

    # 4) Drop exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    dropped = before - len(df)
    if dropped > 0:
        print(f"Dropped duplicate rows: {dropped}")

    # 5) Save CSV
    try:
        df.to_csv(OUT_CSV, index=False, encoding="utf-8")
    except Exception as e:
        fail(f"Failed to write CSV: {e}")

    # 6) Summary
    print("\n✅ Clean CSV created.")
    print(f"Path : {OUT_CSV}")
    print(f"Rows : {len(df)}")
    print(f"Cols : {len(df.columns)}")
    print("Columns:", list(df.columns))

if __name__ == "__main__":
    main()
