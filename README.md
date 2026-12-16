# Kopi & Keys

> Know what an HDB resale flat should cost before you view it.

**Live app:** _coming soon_ · **API docs:** _coming soon_

<!-- TODO: screenshot or GIF here -->

## What it does
Estimates an HDB resale price (with an 80% range) from town, flat type, floor area, storey and remaining lease,
and shows recent comparable sales and the town's price trend. Trained on every resale transaction since Jan 2017
from data.gov.sg, refreshed monthly.

## Architecture
<!-- TODO: Excalidraw diagram -->
data.gov.sg -> ingest.py (GitHub Actions, monthly) -> PostgreSQL -> train.py -> model.joblib -> FastAPI (Docker, Render) <- React PWA (Vercel)

## Model results (time-based split: test = last 6 months)
| Model | Features | MAE (SGD) |
| --- | --- | --- |
| Linear regression | base | TODO |
| HistGradientBoosting | base | TODO |
| HistGradientBoosting | base + MRT distance | TODO |

## Run it locally
```bash
docker compose up -d                                  # Postgres on :5432
cd backend && pip install -r requirements.txt && python ingest.py && python train.py
uvicorn app:app --reload                              # http://localhost:8000/docs
```

## Design decisions
- TODO: why a hash primary key
- TODO: why a time-based split, not a random one
- TODO: why MAE

## What's next
- TODO
