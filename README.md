# RoadCast

RoadCast is a travel reliability dashboard for Minneapolis–Saint Paul. Explore six corridors on an interactive congestion map, compare hourly travel times and delay buffers, and save commutes with a preferred departure time.

[Open the live dashboard](https://roadcast-dashboard.vercel.app) · [OpenAPI specification](https://roadcast-api-wbx4.onrender.com/openapi.json) · [API health](https://roadcast-api-wbx4.onrender.com/api/health)

The dashboard uses simulated 2024 Twin Cities traffic. Its React frontend runs on Vercel, with FastAPI on Render and PostgreSQL on Neon.

## Source and local setup

The full-stack app and its setup instructions are on the [`roadcast-full-stack` branch](https://github.com/sanika2506/RoadCast/tree/roadcast-full-stack#readme).

```sh
git clone --branch roadcast-full-stack https://github.com/sanika2506/RoadCast.git
cd RoadCast
```

See the [implementation guide](https://github.com/sanika2506/RoadCast/blob/roadcast-full-stack/IMPLEMENTATION.md) for the travel-time calculations, simulator, and hosting configuration.

## Research archive

The original [VSEC project](VSEC_DS%20PROJECT/) and [data science notebook](notebooks/RoadCast_Data_Science_Pipeline.ipynb) are in this branch.
