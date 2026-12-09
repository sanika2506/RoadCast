"""Reduce the original RoadCast telemetry CSV to a portable dashboard snapshot."""

import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, quantiles

SNAPSHOT = Path(__file__).with_name("data") / "corridors.json"

# Approximate map traces for the telemetry segment IDs. The CSV contains one point per segment.
ROUTE_TRACES = {
    "SEG_01": [(44.9666, -93.3055), (44.9667, -93.2948), (44.9683, -93.2886),
               (44.9684, -93.2822), (44.9698, -93.2754), (44.9700, -93.2687)],
    "SEG_05": [(44.9752, -93.3830), (44.9728, -93.3712), (44.9726, -93.3513),
               (44.9707, -93.3422), (44.9715, -93.3309), (44.9713, -93.3182)],
    "SEG_08": [(44.8591, -93.1895), (44.8598, -93.2078), (44.8599, -93.2208),
               (44.8612, -93.2306), (44.8616, -93.2455), (44.8617, -93.2691)],
    "SEG_11": [(44.8892, -93.3440), (44.8893, -93.3257), (44.8926, -93.3095),
               (44.8931, -93.2931), (44.8938, -93.2781)],
    "SEG_19": [(44.9672, -93.2879), (44.9728, -93.2847), (44.9780, -93.2757),
               (44.9809, -93.2716), (44.9854, -93.2651), (44.9891, -93.2595)],
    "SEG_20": [(44.9588, -93.2247), (44.9646, -93.2127), (44.9605, -93.1976),
               (44.9557, -93.1734), (44.9556, -93.1657)],
}


def build_profiles(csv_path: Path) -> list[dict]:
    """Use the historical mean and empirical 95th percentile for each hour."""
    times: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    segments: dict[str, tuple[str, float, float]] = {}
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            segment = row["segment_id"]
            if segment not in ROUTE_TRACES:
                continue
            distance = float(row["segment_length_km"])
            free_speed = float(row["free_flow_speed"])
            speed = float(row["speed_kmh"])
            if not all(math.isfinite(value) and value > 0 for value in (distance, free_speed, speed)):
                raise ValueError(f"Invalid distance or speed for {segment}.")
            hour = datetime.fromisoformat(row["timestamp"]).hour
            metadata = (row["segment_name"], distance, distance * 60 / free_speed)
            if segments.setdefault(segment, metadata) != metadata:
                raise ValueError(f"Inconsistent corridor metadata for {segment}.")
            times[segment][hour].append(distance * 60 / speed)

    profiles = []
    for segment, coordinates in ROUTE_TRACES.items():
        series = times[segment]
        if set(series) != set(range(24)) or any(len(values) < 2 for values in series.values()):
            raise ValueError(f"{segment} needs at least two observations per hour.")
        name, distance, free_flow = segments[segment]
        samples = [minutes for values in series.values() for minutes in values]
        on_time = sum(minutes <= free_flow * 1.35 for minutes in samples) / len(samples)
        congested = sum(minutes > free_flow / 0.65 for minutes in samples) / len(samples)
        level = "High" if congested >= 0.16 else "Moderate" if congested >= 0.15 else "Low"
        hourly = []
        for hour in range(24):
            values = series[hour]
            average = mean(values)
            p95 = quantiles(values, n=20, method="inclusive")[-1]
            hourly.append({
                "hour_of_day": hour,
                "avg_travel_time_mins": round(average, 2),
                "buffer_time_mins": round(max(0, p95 - average), 2),
            })
        profiles.append({
            "source_key": segment,
            "name": name,
            "origin_lat": coordinates[0][0],
            "origin_lng": coordinates[0][1],
            "dest_lat": coordinates[-1][0],
            "dest_lng": coordinates[-1][1],
            "route_coordinates": coordinates,
            "distance_km": distance,
            "reliability_score": round(on_time * 100),
            "congestion_level": level,
            "hourly": hourly,
        })
    return profiles


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    args = parser.parse_args()
    profiles = build_profiles(args.csv_path)
    SNAPSHOT.parent.mkdir(exist_ok=True)
    SNAPSHOT.write_text(json.dumps(profiles, separators=(",", ":")) + "\n", encoding="utf-8")
