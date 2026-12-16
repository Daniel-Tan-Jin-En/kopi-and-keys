-- One row per resale transaction. The source has no ID, so row_hash (md5 of all source columns) is the key.
CREATE TABLE IF NOT EXISTS resale (
  row_hash        TEXT PRIMARY KEY,
  month           DATE NOT NULL,
  town            TEXT NOT NULL,
  flat_type       TEXT NOT NULL,
  block           TEXT,
  street_name     TEXT,
  storey_range    TEXT,
  floor_area_sqm  NUMERIC(6,1),
  flat_model      TEXT,
  lease_commence  INT,
  remaining_lease TEXT,
  resale_price    NUMERIC(12,2) NOT NULL,
  ingested_at     TIMESTAMPTZ DEFAULT now()
);

-- Geocoded blocks (Phase 4). Fill once, reuse forever.
CREATE TABLE IF NOT EXISTS blocks (
  block       TEXT,
  street_name TEXT,
  lat         DOUBLE PRECISION,
  lon         DOUBLE PRECISION,
  mrt_km      NUMERIC(5,2),
  PRIMARY KEY (block, street_name)
);

-- TODO (Phase 6): add an index that speeds up /comparables, then compare EXPLAIN ANALYZE before and after.
