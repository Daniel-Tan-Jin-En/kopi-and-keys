"""Every MRT station open in December 2026 (no LRT). Run this file to check OneMap finds each one."""

STATIONS = [
    # North-South Line
    "JURONG EAST", "BUKIT BATOK", "BUKIT GOMBAK", "CHOA CHU KANG", "YEW TEE", "KRANJI",
    "MARSILING", "WOODLANDS", "ADMIRALTY", "SEMBAWANG", "CANBERRA", "YISHUN", "KHATIB",
    "YIO CHU KANG", "ANG MO KIO", "BISHAN", "BRADDELL", "TOA PAYOH", "NOVENA", "NEWTON",
    "ORCHARD", "SOMERSET", "DHOBY GHAUT", "CITY HALL", "RAFFLES PLACE", "MARINA BAY",
    "MARINA SOUTH PIER",
    # East-West Line
    "PASIR RIS", "TAMPINES", "SIMEI", "TANAH MERAH", "BEDOK", "KEMBANGAN", "EUNOS",
    "PAYA LEBAR", "ALJUNIED", "KALLANG", "LAVENDER", "BUGIS", "TANJONG PAGAR",
    "OUTRAM PARK", "TIONG BAHRU", "REDHILL", "QUEENSTOWN", "COMMONWEALTH", "BUONA VISTA",
    "DOVER", "CLEMENTI", "CHINESE GARDEN", "LAKESIDE", "BOON LAY", "PIONEER", "JOO KOON",
    "GUL CIRCLE", "TUAS CRESCENT", "TUAS WEST ROAD", "TUAS LINK", "EXPO", "CHANGI AIRPORT",
    # North East Line
    "HARBOURFRONT", "CHINATOWN", "CLARKE QUAY", "LITTLE INDIA", "FARRER PARK", "BOON KENG",
    "POTONG PASIR", "WOODLEIGH", "SERANGOON", "KOVAN", "HOUGANG", "BUANGKOK", "SENGKANG",
    "PUNGGOL", "PUNGGOL COAST",
    # Circle Line
    "BRAS BASAH", "ESPLANADE", "PROMENADE", "NICOLL HIGHWAY", "STADIUM", "MOUNTBATTEN",
    "DAKOTA", "MACPHERSON", "TAI SENG", "BARTLEY", "LORONG CHUAN", "MARYMOUNT", "CALDECOTT",
    "BOTANIC GARDENS", "FARRER ROAD", "HOLLAND VILLAGE", "ONE-NORTH", "KENT RIDGE",
    "HAW PAR VILLA", "PASIR PANJANG", "LABRADOR PARK", "TELOK BLANGAH", "BAYFRONT",
    "KEPPEL", "CANTONMENT", "PRINCE EDWARD ROAD",
    # Downtown Line
    "BUKIT PANJANG", "CASHEW", "HILLVIEW", "HUME", "BEAUTY WORLD", "KING ALBERT PARK",
    "SIXTH AVENUE", "TAN KAH KEE", "STEVENS", "ROCHOR", "DOWNTOWN", "TELOK AYER",
    "FORT CANNING", "BENCOOLEN", "JALAN BESAR", "BENDEMEER", "GEYLANG BAHRU", "MATTAR",
    "UBI", "KAKI BUKIT", "BEDOK NORTH", "BEDOK RESERVOIR", "TAMPINES WEST", "TAMPINES EAST",
    "UPPER CHANGI", "XILIN", "SUNGEI BEDOK",
    # Thomson-East Coast Line
    "WOODLANDS NORTH", "WOODLANDS SOUTH", "SPRINGLEAF", "LENTOR", "MAYFLOWER", "BRIGHT HILL",
    "UPPER THOMSON", "NAPIER", "ORCHARD BOULEVARD", "GREAT WORLD", "HAVELOCK", "MAXWELL",
    "SHENTON WAY", "GARDENS BY THE BAY", "TANJONG RHU", "KATONG PARK", "TANJONG KATONG",
    "MARINE PARADE", "MARINE TERRACE", "SIGLAP", "BAYSHORE", "BEDOK SOUTH",
]


def check():
    """print every station that OneMap can't find, or matches to something else"""
    import time
    import requests
    from onemap import BASE, get_token

    token = get_token()
    problems = 0
    for name in STATIONS:
        r = requests.get(
            f"{BASE}/common/elastic/search",
            params={"searchVal": f"{name} MRT STATION", "returnGeom": "Y",
                    "getAddrDetails": "Y", "pageNum": 1},
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        r.raise_for_status()
        results = r.json()["results"]
        found = results[0]["SEARCHVAL"] if results else "NOTHING"
        if not found.upper().startswith(f"{name} MRT STATION"):
            problems += 1
            print(f"{name}: OneMap's first match was {found}")
        time.sleep(0.25)
    print(f"checked {len(STATIONS)} stations, {problems} to look at")


if __name__ == "__main__":
    check()
