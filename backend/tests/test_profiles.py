"""Verify the bundled data and the telemetry reduction used to reproduce it."""

import csv
import json

import pytest

from app.traffic_profiles import ROUTE_TRACES, SNAPSHOT, build_profiles


def test_packaged_profiles_cover_all_corridors_and_hours() -> None:
    profiles = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert {profile["source_key"] for profile in profiles} == set(ROUTE_TRACES)
    assert {profile["congestion_level"] for profile in profiles} == {"Low", "Moderate", "High"}
    for profile in profiles:
        assert len(profile["route_coordinates"]) >= 2
        assert [row["hour_of_day"] for row in profile["hourly"]] == list(range(24))
        assert all(row["buffer_time_mins"] >= 0 for row in profile["hourly"])


def test_profiles_derive_hourly_mean_and_buffer_from_csv(tmp_path) -> None:
    path = tmp_path / "telemetry.csv"
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["segment_id", "segment_name", "segment_length_km", "free_flow_speed",
                         "speed_kmh", "timestamp"])
        for segment in ROUTE_TRACES:
            for hour in range(24):
                writer.writerow([segment, segment, 6, 60, 60, f"2024-01-01 {hour:02}:00"])
                writer.writerow([segment, segment, 6, 60, 30, f"2024-01-02 {hour:02}:00"])
    profiles = build_profiles(path)
    assert profiles[0]["reliability_score"] == 50
    assert profiles[0]["congestion_level"] == "High"
    assert profiles[0]["hourly"][0] == {
        "hour_of_day": 0,
        "avg_travel_time_mins": 9,
        "buffer_time_mins": 2.7,
    }


def test_incomplete_csv_is_rejected(tmp_path) -> None:
    path = tmp_path / "empty.csv"
    path.write_text("segment_id\n", encoding="utf-8")
    with pytest.raises(ValueError, match="observations per hour"):
        build_profiles(path)
