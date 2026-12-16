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
    # TODO: requests.get(...) with params resource_id, limit, offset; raise_for_status; return records
    raise NotImplementedError


def fetch_all() -> list[dict]:
    # TODO: loop over pages until one comes back empty; time.sleep between calls; retry on HTTP 429
    raise NotImplementedError


def row_hash(rec: dict) -> str:
    # TODO: md5 of the FIELDS values joined with "|"
    raise NotImplementedError


def to_row(rec: dict) -> tuple:
    # TODO: (row_hash, month as date 'YYYY-MM-01', town, flat_type, block, street_name, storey_range,
    #        float area, flat_model, int lease_commence, remaining_lease, float price)
    raise NotImplementedError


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
