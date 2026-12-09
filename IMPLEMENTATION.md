# RoadCast implementation

RoadCast serves a year of simulated Twin Cities traffic as daily corridor profiles. The React dashboard reads the catalog and hourly analytics from FastAPI. PostgreSQL stores the catalog, its profiles, and saved commutes.

## Traffic data and calculations

The [archived VSEC project](https://github.com/sanika2506/RoadCast/tree/main#research-archive) uses the UCI Metro Interstate Traffic Volume CSV. Its single westbound I-94 sensor supplies vehicle counts and weather, with no speed or trip-duration measurements. RoadCast uses the existing simulated speed telemetry for the six-corridor travel-time dashboard. [UCI dataset](https://archive.ics.uci.edu/dataset/492/metro+interstate+traffic+volume)

The original RoadCast simulator produced `data/raw/synthetic_traffic_raw.csv`. Its timestamps are treated as local Central Time. The dashboard aggregates the 2024 sample across weekdays and weekends for six original segment IDs. Each hour stores the arithmetic mean of distance ÷ observed speed and the extra minutes needed to reach the 95th-percentile travel time. The buffer is floored at zero. The chart marks the hour with the lowest mean plus buffer and resolves ties to the earliest hour.

The reliability score is the percentage of simulated observations completed within 135% of free-flow travel time, rounded to an integer. An observation is congested when its speed is below 65% of free-flow speed, following the legacy high-or-severe cutoff. The corridor badge is High when at least 16% of samples are congested, Moderate from 15% up to 16%, and Low below 15%. Those badge cutoffs summarize this demo dataset. The original telemetry provides a single location per corridor. The approximate map traces are maintained in `backend/app/traffic_profiles.py`.

The deployed backend seeds from the packaged `backend/app/data/corridors.json`. To regenerate it from the raw data, run the following from the Git repository root. If the raw CSV is absent, first install the simulator dependencies with `python -m pip install -r requirements-data.txt` and run `python -m src.generate_synthetic_data` from the root.

```sh
cd backend
python -m app.traffic_profiles ../data/raw/synthetic_traffic_raw.csv
python -m app.seed
```

The seed creates tables on first run and upserts by source segment and hour. The transaction keeps the catalog and hourly data in sync. Existing saved commutes continue to point to the same corridor IDs after reseeding.

## Saved commutes

The browser creates a random 256-bit key in local storage and passes it as `X-Commute-Key`. The API stores its SHA-256 hash with each saved commute and applies ownership to reads, updates, and deletes. Saved commutes persist across reloads in the same browser and origin. A different browser, domain, or cleared storage starts a new list.

## Deploy on the free tiers

The live dashboard is built from `frontend/` on the `roadcast-full-stack` branch. The Vercel project is deployed with the CLI, and the Render Blueprint tracks that branch for backend changes.

1. Create a Neon project and copy a PostgreSQL connection string with TLS enabled, typically `sslmode=require`. A pooled URL is suitable for the API. Keep this value in Render's environment settings. [Neon connection guide](https://neon.com/docs/connect/connect-from-any-app)
2. Connect the repository to Render as a Blueprint using the root `render.yaml`. Enter the connection string as `DATABASE_URL` and the eventual Vercel origin as `CORS_ORIGINS`. If the Vercel domain is pending, set the precise origin once assigned. The free Python web service installs the backend, seeds PostgreSQL on startup, and checks `/api/health`. [Render Blueprint reference](https://render.com/docs/blueprint-spec)
3. Import the same repository into Vercel with `frontend` as the Root Directory and Vite as the framework. Set `VITE_API_URL` to the Render service origin, for example `https://<your-api>.onrender.com`, then deploy. Changes to this value require a frontend rebuild. [Vite on Vercel](https://vercel.com/docs/frameworks/frontend/vite)
4. Set Render's `CORS_ORIGINS` to the exact Vercel origin, including `https://`. For additional preview origins, list them explicitly with commas. Open the public dashboard and verify that the catalog loads, selecting a route changes the chart, and a saved commute survives reload. [Render health checks](https://render.com/docs/health-checks)

Render free services can take longer to answer the first request after an idle period. Map imagery is fetched directly from OpenStreetMap and retains attribution. [Render free service limits](https://render.com/docs/free) · [OpenStreetMap tile policy](https://operations.osmfoundation.org/policies/tiles/)
