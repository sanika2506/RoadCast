"""Exercise the HTTP API against a scratch PostgreSQL database when configured."""

import os
from secrets import token_hex

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_engine
from app.main import app
from app.models import SavedRoute
from app.seed import seed

client = TestClient(app)


@pytest.fixture
def seeded_db(monkeypatch):
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set TEST_DATABASE_URL to a scratch PostgreSQL database.")
    monkeypatch.setenv("DATABASE_URL", url)
    get_engine.cache_clear()
    try:
        seed()
        yield
    finally:
        get_engine().dispose()
        get_engine.cache_clear()


def test_health_and_local_cors() -> None:
    assert client.get("/api/health").json() == {"status": "ok"}
    response = client.options("/api/saved-routes", headers={
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "PUT",
        "Access-Control-Request-Headers": "content-type,x-commute-key",
    })
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_catalog_and_analytics(seeded_db) -> None:
    corridors = client.get("/api/corridors").json()
    assert len(corridors) == 6
    for corridor in corridors:
        coordinates = corridor["route_coordinates"]
        assert coordinates[0] == [corridor["origin_lat"], corridor["origin_lng"]]
        rows = client.get(f"/api/corridors/{corridor['id']}/analytics").json()
        assert [row["hour_of_day"] for row in rows] == list(range(24))
    assert client.get("/api/corridors/999999/analytics").status_code == 404


def test_saved_route_lifecycle_and_owner_isolation(seeded_db) -> None:
    corridors = client.get("/api/corridors").json()
    primary_key = token_hex(32)
    owner = {"X-Commute-Key": primary_key}
    other_owner = {"X-Commute-Key": token_hex(32)}
    route = {"corridor_id": corridors[0]["id"], "user_label": "  Morning  ",
             "preferred_departure_hour": 8, "notes": "Via the tunnel"}
    assert client.get("/api/saved-routes").status_code == 422
    assert client.post("/api/saved-routes", headers=owner, json={
        **route, "preferred_departure_hour": 24,
    }).status_code == 422
    assert client.post("/api/saved-routes", headers=owner, json={
        **route, "corridor_id": 999999,
    }).status_code == 404
    response = client.post("/api/saved-routes", headers=owner, json=route)
    assert response.status_code == 201
    saved = response.json()
    path = f"/api/saved-routes/{saved['id']}"
    try:
        assert saved["user_label"] == "Morning"
        assert saved["corridor"]["id"] == route["corridor_id"]
        assert "owner_key_hash" not in saved
        with Session(get_engine()) as session:
            stored = session.scalar(select(SavedRoute).where(SavedRoute.id == saved["id"]))
            assert stored is not None and stored.owner_key_hash != primary_key
        assert client.get("/api/saved-routes", headers=other_owner).json() == []
        assert client.put(path, headers=other_owner, json=route).status_code == 404
        assert client.delete(path, headers=other_owner).status_code == 404
        seed()
        assert client.get("/api/saved-routes", headers=owner).json() == [saved]
        response = client.put(path, headers=owner, json={
            **route, "user_label": "Evening", "corridor_id": corridors[1]["id"],
            "preferred_departure_hour": 17, "notes": None,
        })
        assert response.status_code == 200
        assert response.json()["corridor"]["id"] == corridors[1]["id"]
        assert response.json()["user_label"] == "Evening"
        assert client.delete(path, headers=owner).status_code == 204
        assert client.get("/api/saved-routes", headers=owner).json() == []
    finally:
        client.delete(path, headers=owner)
