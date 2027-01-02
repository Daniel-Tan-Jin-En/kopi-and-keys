"""Phase 4 (optional): geocode each block once with OneMap and store distance to the nearest MRT station."""
import requests
from onemap import get_token
import math, os, time
import psycopg
from stations import STATIONS

SEARCH = "https://www.onemap.gov.sg/api/common/elastic/search"   # check OneMap docs: a token may be required


def geocode(query, token):
    """'ANG MO KIO MRT STATION' -> (1.37, 103.85)"""
    r = requests.get(
        SEARCH,
        params={"searchVal": query, "returnGeom": "Y", "getAddrDetails": "Y", "pageNum": 1},
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    r.raise_for_status()
    results = r.json()["results"]
    if len(results) == 0:
        return None
    first = results[0]
    return float(first["LATITUDE"]), float(first["LONGITUDE"])

def find_station(name, token):
    """'ANG MO KIO MRT STATION' -> (1.37, 103.85)"""
    r = requests.get(
        SEARCH,
        params={"searchVal": name + " MRT STATION", "returnGeom": "Y", "getAddrDetails": "Y", "pageNum": 1},
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    r.raise_for_status()
    results = r.json()["results"]
    if len(results) == 0:
            return None
    for x in range(len(results)):
        curr = results[x]
        if curr["SEARCHVAL"].startswith(name + " MRT STATION"):
            return float(curr["LATITUDE"]), float(curr["LONGITUDE"])


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)
    lat_gap = lat1 - lat2
    lon_gap = lon1 - lon2
    a = math.sin(lat_gap / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(lon_gap / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))

def nearest_km(lat, lon, stations):
    """distance in km to the closest station"""
    distances = []
    for station_lat, station_lon in stations:
        distances.append(haversine_km(lat, lon, station_lat, station_lon))
    return min(distances)

def main():
    token = get_token()

    # find where each station is
    stations = []
    for name in STATIONS:
        place = find_station(name, token)
        if place is None:
            print("station not found:", name)
        else:
            stations.append(place)
        time.sleep(0.25)

    # get 5 blocks from Neon
    query = "SELECT DISTINCT block, street_name FROM resale WHERE town = 'ANG MO KIO' LIMIT 5"
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        rows = conn.execute(query).fetchall()

    # find each block's nearest station
    for block, street in rows:
        place = geocode(f"{block} {street}", token)
        if place is None:
            print("block not found:", block, street)
            continue
        lat, lon = place
        print(block, street, round(nearest_km(lat, lon, stations), 2), "km")
        time.sleep(0.25)


if __name__ == "__main__":
    main()
