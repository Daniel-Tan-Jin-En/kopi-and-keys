import joblib
import pandas as pd
from features import build_features

model = joblib.load("model.joblib")    # open the saved model

flat = pd.DataFrame([{                 # a table with just one flat
    "town": "BEDOK",
    "flat_type": "4 ROOM",
    "floor_area_sqm": 92,
    "storey_range": "07 TO 09",
    "remaining_lease": "70 years 03 months",
    "month": "2026-12",
}])

price = model.predict(build_features(flat))[0]
print(f"${price:,.0f}")