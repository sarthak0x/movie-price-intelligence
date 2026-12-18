# Movie Price Intelligence v2 — Indore web starter

A production-oriented starter for a cinema ticket-price intelligence web product. It contains a Streamlit dashboard, FastAPI endpoints, SQLAlchemy persistence (SQLite locally; PostgreSQL via `DATABASE_URL`), CSV ingestion, and a Random Forest baseline evaluated with a chronological holdout.

## Important source-status statement

**No live BookMyShow, PVR INOX, or District API is connected.** The provider module defines an adapter contract only. Add a provider implementation only after receiving documented API credentials and permission. Do not scrape private endpoints, bypass controls, or claim live prices from the sample data.

## 1. Run locally

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

The app opens at `http://localhost:8501`. Local SQLite database: `movieintel.db`.

## 2. Import data

Use the dashboard's CSV uploader or call the API. Required columns:

`captured_at,show_date,city,theatre,movie,showtime,ticket_price_inr,occupancy_pct,format,seat_class`

Optional columns: `platform,fees_included`.

Capture the same show repeatedly (e.g. 14, 7, 3, 1 days before the show). Do not mix totals with/without convenience fees. Occupancy must be a sourced observation or clearly marked estimate; do not invent it. `captured_at` and `show_date` must be parseable timestamps.

## 3. Run the API

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

- `GET /health`
- `GET /history?city=Indore`
- `POST /ingest/csv` — multipart CSV; requires `X-Ingest-Token` matching `INGEST_API_TOKEN`.
- `POST /train?city=Indore`
- `POST /predict` — JSON request matching `movieintel/schema.py`.
- Interactive docs: `/docs`.

Set a strong random `INGEST_API_TOKEN` before exposing the API publicly. Use HTTPS, restrict CORS, add user authentication/rate limits, and keep secrets out of source control before public launch.

## 4. PostgreSQL

Create a PostgreSQL database with a managed provider such as Supabase. Copy its server-side connection string into `DATABASE_URL`. For persistent backend servers use a direct connection; for IPv4-only environments or short-lived connections use the provider's recommended pooler mode. Never put database credentials in frontend/browser code or commit `.env`.

Example format (replace with the exact value supplied by your database provider):

`postgresql+psycopg://USER:PASSWORD@HOST:5432/postgres`

## 5. Model behaviour

The baseline uses a Random Forest regressor. Validation is chronological: earlier captured observations train the model and later observations are held out. The reported MAE is a historical backtest metric, not a guarantee. The current model requires at least 50 valid rows. A robust commercial model needs far more independent show sessions and repeat snapshots, and evaluation grouped by session/time to prevent leakage.

Occupancy is currently supplied by the user/imported data. The forecast is conditional on that value. It is not a live demand forecast unless an authorised feed provides inventory/occupancy observations.

## 6. Provider integrations

Implement a class in `movieintel/providers.py` for each provider only after obtaining official partner documentation, credentials, permitted fields, rate limits and commercial-use rights. Map provider responses into `SnapshotIn`. Store raw source name, capture timestamp, currency/fee treatment, show/session identifier and source record ID. Respect retention and attribution requirements.

Potential providers to approach: BookMyShow, PVR INOX, District and individual Indore cinema operators. Availability of a public API is not assumed.

## 7. Deploy the web UI

For a first public web deployment, push this repository to GitHub and deploy `app.py` on Streamlit Community Cloud. Configure `DATABASE_URL` in the deployment's Secrets. A local SQLite file is not durable across restarts/redeploys; use managed PostgreSQL for production. The Streamlit UI and FastAPI API are separate processes: deploy the API on a persistent backend host if you need external ingestion or mobile clients.

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud

## 8. Before calling this production-ready

- Obtain provider agreements and API access.
- Add authentication, role-based access, rate limiting, audit logs and privacy policy.
- Add robust session identifiers and duplicate/idempotency rules.
- Track base fare, fees, coupons, payment offers and final payable total separately.
- Add source freshness indicators and missing-data handling.
- Add model versioning, scheduled retraining, drift monitoring and per-theatre evaluation.
- Backtest against future observations and compare against simple baselines.
- Add alert delivery (email/push) only after user consent.
- Add monitoring, backups, migrations and incident handling.
