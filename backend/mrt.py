"""Phase 4 (optional): geocode each block once with OneMap and store distance to the nearest MRT station."""
import math, time
import requests

SEARCH = "https://www.onemap.gov.sg/api/common/elastic/search"   # check OneMap docs: a token may be required


def geocode(query: str) -> tuple[float, float] | None:
    r = requests.get(SEARCH, params={"searchVal": query, "returnGeom": "Y",
                                     "getAddrDetails": "Y", "pageNum": 1}, timeout=10)
    r.raise_for_status()
    # TODO: take the first result's LATITUDE and LONGITUDE, or return None
    raise NotImplementedError


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    # TODO: great-circle distance in km (look up the formula and type it out)
    raise NotImplementedError


def main():
    # TODO:
    # 1. Build a list of MRT stations with lat/lon (geocode "<NAME> MRT STATION" for each name)
    # 2. SELECT DISTINCT block, street_name FROM resale that are NOT already in blocks
    # 3. geocode each, compute nearest-station distance, INSERT INTO blocks; time.sleep(0.25) between calls
    raise NotImplementedError


if __name__ == "__main__":
    main()
