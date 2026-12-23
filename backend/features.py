"""Phase 4: cleaning + features. Used by BOTH train.py and app.py, so training and serving match."""
import re
import pandas as pd


def lease_years(text: str) -> float:
    """'61 years 04 months' -> 61.33, '65 years' -> 65.0"""
    m = re.match(r"(\d+) years?(?: (\d+) months?)?", str(text))
    if m is None:
        return float("nan")
    if m.group(2) == None:
        dec = 0
    else:
        dec = float(m.group(2)) / 12
    return float(m.group(1)) + dec


def storey_mid(rng: str) -> int:
    """'07 TO 09' -> 8"""
    rng_list = rng.split(" TO ")
    med = (int(rng_list[0]) + int(rng_list[1])) // 2
    return med

def months_since_2017(month: str) -> int:
    """'2017-01' -> 0, '2026-12' -> 119"""
    curr_yr, curr_mth = month.split("-")
    yrs_btwn = int(curr_yr) - 2017
    mths_btwn = int(curr_mth) - 1
    return yrs_btwn * 12 + mths_btwn


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    out["town"] = df["town"]
    out["flat_type"] = df["flat_type"]
    out["floor_area_sqm"] = df["floor_area_sqm"].astype(float)
    out["storey"] = df["storey_range"].map(storey_mid)
    out["lease_left"] = df["remaining_lease"].map(lease_years)
    out["months_since_2017"] = df["month"].astype(str).str[:7].map(months_since_2017)
    # TODO (optional): out["mrt_km"] from the blocks table
    return out
