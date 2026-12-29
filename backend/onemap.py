import os
import requests
from dotenv import load_dotenv

load_dotenv()
BASE = "https://www.onemap.gov.sg/api"

SHORT = {
    "AVENUE": "AVE",
    "STREET": "ST",
    "ROAD": "RD",
    "DRIVE": "DR",
    "CRESCENT": "CRES",
    "CLOSE": "CL",
    "PLACE": "PL",
    "CENTRAL": "CTRL",
    "NORTH": "NTH",
    "SOUTH": "STH",
    "BUKIT": "BT",
    "JALAN": "JLN",
    "LORONG": "LOR",
    "UPPER": "UPP",
    "COMMONWEALTH": "C'WEALTH",
}

def short_street(name):
    """'ANG MO KIO AVENUE 10' -> 'ANG MO KIO AVE 10'"""
    words = name.split()
    new_words = []
    for word in words:
        if word in SHORT:
            new_words.append(SHORT[word])
        else:
            new_words.append(word)
    return " ".join(new_words)


def find_address(postal):
    """'560406' -> {'block': '406', 'street': 'ANG MO KIO AVE 10'}"""
    login = {"email": os.environ["ONEMAP_EMAIL"], "password": os.environ["ONEMAP_PASSWORD"]}
    r = requests.post(f"{BASE}/auth/post/getToken", json=login, timeout=10)
    r.raise_for_status()
    token = r.json()["access_token"]

    r = requests.get(
        f"{BASE}/common/elastic/search",
        params={"searchVal": postal, "returnGeom": "Y", "getAddrDetails": "Y", "pageNum": 1},
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    r.raise_for_status()
    results = r.json()["results"]
    if len(results) == 0:
        return None
    first = results[0]
    return {"block": first["BLK_NO"], "street": short_street(first["ROAD_NAME"])}

print(find_address("560406"))
print(find_address("000000"))