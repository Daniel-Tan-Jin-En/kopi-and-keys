"""Phase 6: FastAPI service. Run: uvicorn app:app --reload, then open http://localhost:8000/docs"""
import joblib, pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from features import build_features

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

class Flat(BaseModel):
    town: str
    flat_type: str
    floor_area_sqm: float = Field(gt=20, lt=300)
    storey_range: str        # "07 TO 09"
    remaining_lease: str     # "72 years 03 months"
    month: str               # "2026-12"


@app.get("/health")
def health():
    return {"ok": True}

    
@app.post("/predict")
def predict(flat: Flat):
    if flat.town not in TOWNS:
        raise HTTPException(status_code = 422, detail="Unknown town")
    if flat.flat_type not in FLAT_TYPES:
        raise HTTPException(status_code = 422, detail="Uknown flat type")
    X = build_features(pd.DataFrame([flat.model_dump()]))
    price = float(model.predict(X)[0])
    low = float(low_model.predict(X)[0])
    high = float(high_model.predict(X)[0])
    # the 3 models are trained separately, so they can disagree
    low = min(low, price)
    high = max(high, price)
    return {"price": round(price, -3), "low": round(low, -3), "high": round(high, -3)}

# TODO: GET /comparables?town=&flat_type=   -> 10 most recent similar sales
# TODO: GET /trend?town=                   -> median price per month
