# backend/main.py
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
from typing import List

# Load dataset
DATA_PATH = "data/final_dataset_clean.csv"
try:
    df = pd.read_csv(DATA_PATH)
except Exception as e:
    raise RuntimeError(f"❌ Failed to load dataset {DATA_PATH}: {e}")

# Normalize keys
def _keyify(s: str) -> str:
    return str(s).strip().lower()

for col in [
    "Wall Colour", "Sub Colour", "Room Type", "Curtain Style", "Budget",
    "Curtain Colour", "Curtain Design", "Curtain Fabric", "Furniture",
    "Reccomended curtain Image"
]:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

df["_wall"] = df["Wall Colour"].str.lower()
df["_room"] = df["Room Type"].str.lower()
df["_budg"] = df["Budget"].str.lower()

# --- App setup ---
app = FastAPI(title="Curtain Advisor (Rule-Based)", version="1.0")

# Allow CORS for frontend (later we'll open index.html locally)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Models ---
class RecommendReq(BaseModel):
    wall_colour: str
    sub_colour: str
    room_type: str
    budget: str

# --- Helper ---
def _unique(col: str, filt=None) -> List[str]:
    subset = df if filt is None else df.query(filt)
    return sorted(subset[col].dropna().unique().tolist())

# --- Endpoints ---
@app.get("/health")
def health():
    return {"ok": True, "rows": int(df.shape[0])}

# --- Endpoints (ALL options from dataset) ---

@app.get("/options/wall-colours")
def wall_colours() -> List[str]:
    # All unique wall colours
    return sorted(df["Wall Colour"].dropna().unique().tolist())

@app.get("/options/sub-colours")
def sub_colours() -> List[str]:
    # All unique sub colours (≈ 78/79)
    return sorted(df["Sub Colour"].dropna().unique().tolist())

@app.get("/options/room-types")
def room_types() -> List[str]:
    # All unique room types
    return sorted(df["Room Type"].dropna().unique().tolist())

@app.get("/options/budgets")
def budgets() -> List[str]:
    # All unique budgets, but keep logical order High > Medium > Low
    uniq = set(df["Budget"].dropna().unique().tolist())
    # canonical order preference; include only those present in dataset
    order = ["High", "Medium", "Low"]
    ordered = [b for b in order if b in uniq]
    # any extra uncommon labels also appended alphabetically
    extras = sorted(list(uniq - set(order)))
    return ordered + extras


@app.post("/recommend")
def recommend(req: RecommendReq):
    wc = _keyify(req.wall_colour)
    sc = _keyify(req.sub_colour)
    rt = _keyify(req.room_type)
    bg = _keyify(req.budget)

    cand = df[(df["_wall"] == wc) & (df["_room"] == rt) & (df["_budg"] == bg)]
    if cand.empty:
        raise HTTPException(status_code=404, detail="No exact match found in dataset.")
    row = cand.iloc[0]

    return {
        "ok": True,
        "data": {
            "curtain_style":  row["Curtain Style"],
            "curtain_colour": row["Curtain Colour"],
            "curtain_design": row["Curtain Design"],
            "curtain_fabric": row["Curtain Fabric"],
            "furniture":      row["Furniture"],
            "image_url":      row["Reccomended curtain Image"],
        },
        "match_count": int(cand.shape[0]),
    }
@app.get("/")
def home():
    return {"message": "Curtain Advisor API running. Try /health or /options/wall-colours"}
