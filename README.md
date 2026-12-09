# RoadCast

RoadCast helps Twin Cities commuters compare travel times across six corridors. It combines an interactive congestion map with hourly travel estimates and a browser-specific list of saved commutes.

## Try the live demo

| Resource | Link |
| --- | --- |
| Vercel dashboard | [Open RoadCast](https://roadcast-dashboard.vercel.app) |
| FastAPI reference | [OpenAPI specification](https://roadcast-api-wbx4.onrender.com/openapi.json) |
| Render API | [Health check](https://roadcast-api-wbx4.onrender.com/api/health) |

- Select a corridor on the map or in the sidebar to see its travel-time profile.
- Compare the average travel time and the buffer to the 95th percentile across 24 hours. The chart highlights the hour with the lowest combined time.
- Save a departure hour and an optional note. Edit or delete saved commutes from the same browser.

The dashboard uses simulated 2024 Twin Cities traffic. The first API request after an idle period may take longer on Render’s free tier.

## Architecture

| Directory | Purpose |
| --- | --- |
| `frontend/` | React, TypeScript, Tailwind CSS, Leaflet, Recharts, and Lucide icons. Built with Vite. |
| `backend/` | Python 3.11, FastAPI, Pydantic, SQLAlchemy, and PostgreSQL. Includes the data snapshot and seed command. |
| `src/` | Simulator used to reproduce the dashboard traffic data. |

The original coursework and notebook are in the [research archive](#research-archive).

See [IMPLEMENTATION.md](IMPLEMENTATION.md) for the metric definitions, snapshot regeneration, and deployment instructions for Neon, Render, and Vercel.

## Run locally

Clone the repository.

```sh
git clone https://github.com/sanika2506/RoadCast.git
cd RoadCast
```

Use **Python 3.11**, **Node.js 22.12+ or 24**, and **PostgreSQL**. From the repository root, start the development database with `docker compose up -d db`. If you already have PostgreSQL, create a database and put its connection string in `backend/.env` instead.

In the first terminal, run the API.

```powershell
cd backend
Copy-Item .env.example .env
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m app.seed
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

On macOS or Linux, use `cp .env.example .env`, `python3.11 -m venv .venv`, and `.venv/bin/python` for the remaining commands. If `.env` already exists, keep your values. FastAPI's interactive docs are at [localhost:8000/docs](http://localhost:8000/docs).

In a second terminal, open the dashboard.

```powershell
cd frontend
Copy-Item .env.example .env
npm ci
npm run dev
```

Open [localhost:5173](http://localhost:5173). The development API allows this frontend origin by default. Use `npm run build` to type-check and produce the frontend bundle.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Check whether the API process is responding. |
| GET | `/api/corridors` | List corridor geometry, distance, reliability, and congestion. |
| GET | `/api/corridors/{id}/analytics` | Get 24 hourly averages and delay buffers. |
| GET | `/api/saved-routes` | List saved commutes and their corridor details. |
| POST | `/api/saved-routes` | Save a commute. |
| PUT | `/api/saved-routes/{id}` | Edit a saved commute. |
| DELETE | `/api/saved-routes/{id}` | Delete a saved commute. |

Saved-commute requests require an `X-Commute-Key` header with 64 lowercase hexadecimal characters. The dashboard generates and stores it automatically. POST and PUT bodies take `user_label`, `corridor_id`, `preferred_departure_hour` (0–23 in Central Time), and optional `notes`.

## Verify the backend

Run from `backend/` using Python 3.11. Use a scratch PostgreSQL database for the integration tests. With the included Docker Compose database, run `docker compose exec db createdb -U roadcast roadcast_test` once from the repository root.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:TEST_DATABASE_URL = 'postgresql://roadcast:roadcast@localhost:5432/roadcast_test'
.venv\Scripts\python.exe -m pytest -q
```

The seed data and basic HTTP checks also run without `TEST_DATABASE_URL`. The database integration tests are skipped when that variable is absent.

## Research archive

The original [VSEC project](VSEC_DS%20PROJECT/) and [data science notebook](notebooks/RoadCast_Data_Science_Pipeline.ipynb) are preserved for reference.
