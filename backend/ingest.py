"""Phase 2: load HDB resale transactions from data.gov.sg into Postgres. Safe to re-run."""
import hashlib, os, time
import psycopg, requests
from dotenv import load_dotenv

load_dotenv()
URL = "https://data.gov.sg/api/action/datastore_search"
RID = "d_8b84c4ee58e3cfc0ece0d773c8ca6abc"   # Resale flat prices from Jan 2017 onwards
FIELDS = ["month", "town", "flat_type", "block", "street_name", "storey_range",
          "floor_area_sqm", "flat_model", "lease_commence_date", "remaining_lease", "resale_price"]


def fetch_page(offset: int, limit: int = 5000) -> list[dict]:
    headers = {}
    if os.getenv("DATAGOV_API_KEY"):
        headers["x-api-key"] = os.environ["DATAGOV_API_KEY"]
    # 1. Ask data.gov.sg for one batch of rows
    for attempt in range(5):                  # RETRY: try up to 5 times
        response = requests.get(
            URL,
            params={"resource_id": RID, "limit": limit, "offset": offset},
            headers=headers,
            timeout=30,
        )
        if response.status_code != 429:       # RETRY: not "too many requests"?
            break                             # RETRY: then stop trying
        time.sleep(10)                        # RETRY: otherwise wait, go again

    # 2. Stop with an error if the request failed
    response.raise_for_status()
    # 3. Turn the reply into a dictionary, and return only the flats
    return response.json()["result"]["records"]
    #json is a common text format that programs use to send data to each other

def fetch_all() -> list[dict]:
    all_rows = []                          # every flat we've collected so far
    offset = 0                             # start from the first row
    limit = 5000                           # rows per page
    while True:
        rows = fetch_page(offset, limit)   # get one page
        if len(rows) == 0:                 # empty page: no more data
            break
        all_rows.extend(rows)              # add this page to the big list
        offset += limit                    # move to the next page
        print(f"{len(all_rows)} rows so far")
        time.sleep(1)                      # be polite to the website
    return all_rows

#row_hash gives each sale its own ID, made from the sale's details
#One flat goes in, and one 32-character code comes out
def row_hash(rec: dict) -> str:
    text = "|".join(str(rec[f]) for f in FIELDS)
    return hashlib.md5(text.encode()).hexdigest()
#text.encode() turns the text into bytes, the raw form computers store. md5 only accepts bytes
#hashlib.md5(...) scrambles those bytes into a fingerprint
#.hexdigest() writes the fingerprint as 32 letters and numbers

#to_row takes one flat from the website and gets it ready for your database table
def to_row(rec: dict) -> tuple:
    return (
        row_hash(rec),
        rec["month"] + "-01",          # "2017-04" -> "2017-04-01"
        rec["town"],
        rec["flat_type"],
        rec["block"],
        rec["street_name"],
        rec["storey_range"],
        float(rec["floor_area_sqm"]),   # can have decimals, like 67.5
        rec["flat_model"],
        int(rec["lease_commence_date"]),   # a year, like 1997
        rec["remaining_lease"],
        float(rec["resale_price"]),     # money, can have decimals
    )


def save(conn, rows: list[tuple]) -> int:
    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO resale (row_hash, month, town, flat_type, block, street_name, storey_range,
                   floor_area_sqm, flat_model, lease_commence, remaining_lease, resale_price)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
               ON CONFLICT (row_hash) DO NOTHING""", rows)
        return cur.rowcount   # TODO: check this is really the number of NEW rows


def main():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        inserted = save(conn, [to_row(r) for r in fetch_all()])
        print(f"inserted {inserted} new rows")


if __name__ == "__main__":
    main()
