"""Phase 6: FastAPI service. Run: uvicorn app:app --reload, then open http://localhost:8000/docs"""
import joblib, pandas as pd
import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from features import build_features
from difflib import get_close_matches
from datetime import date
from onemap import find_address

load_dotenv()

app = FastAPI(title="Kopi & Keys API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],   # TODO: add your Vercel URL in Phase 9
    allow_methods=["*"], allow_headers=["*"],
)
model = joblib.load("model.joblib")            # loaded once at startup, not per request
low_model = joblib.load("model_low.joblib")
high_model = joblib.load("model_high.joblib")
TOWNS = model.named_steps["pre"].named_transformers_["cat"].categories_[0].tolist()
FLAT_TYPES = model.named_steps["pre"].named_transformers_["cat"].categories_[1].tolist()

SIZE_QUERY = """
    SELECT flat_type,
           MIN(floor_area_sqm) AS smallest,
           percentile_disc(0.01) WITHIN GROUP (ORDER BY floor_area_sqm) AS usual_low,
           percentile_disc(0.99) WITHIN GROUP (ORDER BY floor_area_sqm) AS usual_high,
           MAX(floor_area_sqm) AS biggest
    FROM resale
    GROUP BY flat_type
"""
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    SIZE_LIMITS = {row["flat_type"]: row for row in conn.execute(SIZE_QUERY)}

class Flat(BaseModel):
    town: str
    flat_type: str
    floor_area_sqm: float 
    storey_range: str        # "07 TO 09"
    remaining_lease: str     # "72 years 03 months"
    month: str               # "2026-12"


@app.get("/health")
def health():
    return {"ok": True}

    
@app.post("/predict")
def predict(flat: Flat):
    flat.town = flat.town.upper()
    if flat.town not in TOWNS:
        raise HTTPException(status_code = 422, detail="Unknown town")
    flat.flat_type = flat.flat_type.upper()
    if flat.flat_type not in FLAT_TYPES:
        raise HTTPException(status_code = 422, detail="Uknown flat type")
    X = build_features(pd.DataFrame([flat.model_dump()]))
    limits = SIZE_LIMITS[flat.flat_type]
    if flat.floor_area_sqm < limits["smallest"] or flat.floor_area_sqm > limits["biggest"]:
        raise HTTPException(
            status_code=422,
            detail=f"No {flat.flat_type} of this size has been sold. Sizes range from {limits['smallest']} to {limits['biggest']} sqm.",
        )
    price = float(model.predict(X)[0])
    low = float(low_model.predict(X)[0])
    high = float(high_model.predict(X)[0])
    # the 3 models are trained separately, so they can disagree
    low = min(low, price)
    high = max(high, price)
    warning = None
    if flat.floor_area_sqm < limits["usual_low"] or flat.floor_area_sqm > limits["usual_high"]:
        warning = "This size is rare for this flat type, so the estimate may be off."
    return {"price": round(price, -3), "low": round(low, -3), "high": round(high, -3), "warning" : warning}

@app.get("/comparables")
def comparables(town: str, flat_type: str):
    town = town.upper()
    if town not in TOWNS:
        #closest first, so matches[0] is always the best guess
        matches = get_close_matches(town, TOWNS, n=1, cutoff=0.6)
        if matches:
            raise HTTPException(status_code=422, detail=f"Unknown town. Did you mean {matches[0]}?")
        raise HTTPException(status_code=422, detail="Unknown town")
    flat_type = flat_type.upper()
    if flat_type not in FLAT_TYPES:
        matches = get_close_matches(flat_type, FLAT_TYPES, n=3, cutoff=0.6)
        options = ", ".join(matches or FLAT_TYPES)
        raise HTTPException(status_code=422, detail=f"Unknown flat type. Choose from: {options}")
    query = """
        SELECT month, storey_range, floor_area_sqm, remaining_lease, resale_price
        FROM resale
        WHERE town = %s AND flat_type = %s
        ORDER BY month DESC
        LIMIT 10
    """
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        return conn.execute(query, (town, flat_type)).fetchall()
# TODO: GET /trend?town=                   -> median price per month


LOOKUP_QUERY = """
    SELECT town, flat_type, lease_commence,
           percentile_disc(0.5) WITHIN GROUP (ORDER BY floor_area_sqm) AS usual_area
    FROM resale
    WHERE block = %s AND street_name = %s
    GROUP BY town, flat_type, lease_commence
"""

@app.get("/lookup")
def lookup(postal: str):
    address = find_address(postal)
    if address is None:
        raise HTTPException(status_code=404, detail="Postal code not found")
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        rows = conn.execute(LOOKUP_QUERY, (address["block"], address["street"])).fetchall()
    if len(rows) == 0:
        raise HTTPException(status_code=404, detail="No HDB resales found at this address")
    lease_left = rows[0]["lease_commence"] + 99 - date.today().year
    return {"address": address, "town": rows[0]["town"], "lease_left": lease_left, "flats": rows}