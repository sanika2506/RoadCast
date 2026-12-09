"""Synthetic traffic telemetry generation module for RoadCast.

Simulates 20 diverse metropolitan road segments over 12 months at hourly
resolution, incorporating segment-specific AM/PM rush peaks, weekend dips,
US federal/state holiday dynamics, precipitation slowdowns (rain/snow),
temperature variations, and stochastic noise.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import holidays
import numpy as np
import pandas as pd

from src.config import (
    CANONICAL_COLUMNS,
    DATA_DIR,
    RANDOM_SEED,
    RAW_DATA_DIR,
    SIMULATION_END_DATE,
    SIMULATION_START_DATE,
)
from src.utils import ensure_directory, setup_logger, timer

logger = setup_logger("roadcast.generate_synthetic_data")

# 20 Realistic Road Segments across Metropolitan Minneapolis / St. Paul Network
SEGMENT_DEFINITIONS: List[Dict] = [
    {"segment_id": "SEG_01", "name": "I-94 EB Lowry Hill Tunnel", "length_km": 4.2, "free_flow": 95.0, "lat": 44.9680, "lon": -93.2885, "am_weight": 2.6, "pm_weight": 2.1, "capacity": 6200},
    {"segment_id": "SEG_02", "name": "I-94 WB Downtown Minneapolis", "length_km": 3.8, "free_flow": 90.0, "lat": 44.9740, "lon": -93.2650, "am_weight": 2.1, "pm_weight": 2.7, "capacity": 6000},
    {"segment_id": "SEG_03", "name": "I-35W NB Crosstown Commons", "length_km": 5.1, "free_flow": 100.0, "lat": 44.8980, "lon": -93.2790, "am_weight": 2.8, "pm_weight": 2.0, "capacity": 6500},
    {"segment_id": "SEG_04", "name": "I-35W SB St Anthony Falls", "length_km": 3.2, "free_flow": 90.0, "lat": 44.9810, "lon": -93.2510, "am_weight": 2.0, "pm_weight": 2.6, "capacity": 5800},
    {"segment_id": "SEG_05", "name": "I-394 EB Golden Valley", "length_km": 6.4, "free_flow": 105.0, "lat": 44.9720, "lon": -93.3420, "am_weight": 2.9, "pm_weight": 1.9, "capacity": 5500},
    {"segment_id": "SEG_06", "name": "I-394 WB Penn Ave Corridor", "length_km": 4.0, "free_flow": 100.0, "lat": 44.9710, "lon": -93.3100, "am_weight": 1.9, "pm_weight": 2.8, "capacity": 5400},
    {"segment_id": "SEG_07", "name": "I-494 EB Bloomington Strip", "length_km": 7.5, "free_flow": 105.0, "lat": 44.8610, "lon": -93.3120, "am_weight": 2.2, "pm_weight": 2.4, "capacity": 6800},
    {"segment_id": "SEG_08", "name": "I-494 WB Airport Connector", "length_km": 6.8, "free_flow": 105.0, "lat": 44.8580, "lon": -93.2250, "am_weight": 2.3, "pm_weight": 2.5, "capacity": 6700},
    {"segment_id": "SEG_09", "name": "I-694 NB New Brighton", "length_km": 8.2, "free_flow": 110.0, "lat": 45.0620, "lon": -93.2100, "am_weight": 2.1, "pm_weight": 2.2, "capacity": 6400},
    {"segment_id": "SEG_10", "name": "I-694 SB Shoreview Bypass", "length_km": 7.9, "free_flow": 110.0, "lat": 45.0710, "lon": -93.1350, "am_weight": 2.0, "pm_weight": 2.3, "capacity": 6300},
    {"segment_id": "SEG_11", "name": "MN-62 EB Crosstown Highway", "length_km": 5.6, "free_flow": 85.0, "lat": 44.8870, "lon": -93.2980, "am_weight": 2.5, "pm_weight": 2.2, "capacity": 4800},
    {"segment_id": "SEG_12", "name": "MN-62 WB Southdale Arterial", "length_km": 5.4, "free_flow": 85.0, "lat": 44.8860, "lon": -93.3350, "am_weight": 2.1, "pm_weight": 2.6, "capacity": 4700},
    {"segment_id": "SEG_13", "name": "MN-100 NB St Louis Park", "length_km": 6.0, "free_flow": 90.0, "lat": 44.9380, "lon": -93.3480, "am_weight": 2.4, "pm_weight": 2.1, "capacity": 5200},
    {"segment_id": "SEG_14", "name": "MN-100 SB Edina Crossing", "length_km": 5.8, "free_flow": 90.0, "lat": 44.9050, "lon": -93.3470, "am_weight": 2.0, "pm_weight": 2.5, "capacity": 5100},
    {"segment_id": "SEG_15", "name": "MN-77 NB Cedar Ave Bridge", "length_km": 4.5, "free_flow": 95.0, "lat": 44.8450, "lon": -93.2380, "am_weight": 2.7, "pm_weight": 1.8, "capacity": 5600},
    {"segment_id": "SEG_16", "name": "MN-77 SB Mall of America", "length_km": 4.8, "free_flow": 95.0, "lat": 44.8520, "lon": -93.2420, "am_weight": 1.8, "pm_weight": 2.6, "capacity": 5500},
    {"segment_id": "SEG_17", "name": "I-35E NB Downtown St Paul", "length_km": 3.9, "free_flow": 80.0, "lat": 44.9450, "lon": -93.1020, "am_weight": 2.3, "pm_weight": 2.2, "capacity": 4600},
    {"segment_id": "SEG_18", "name": "I-35E SB Capitol Interchange", "length_km": 4.1, "free_flow": 80.0, "lat": 44.9600, "lon": -93.0950, "am_weight": 2.1, "pm_weight": 2.4, "capacity": 4500},
    {"segment_id": "SEG_19", "name": "Hennepin Ave Downtown Arterial", "length_km": 2.6, "free_flow": 55.0, "lat": 44.9820, "lon": -93.2690, "am_weight": 2.2, "pm_weight": 2.4, "capacity": 2800},
    {"segment_id": "SEG_20", "name": "University Ave Transit Corridor", "length_km": 5.0, "free_flow": 60.0, "lat": 44.9630, "lon": -93.1890, "am_weight": 2.0, "pm_weight": 2.3, "capacity": 3100},
]


def generate_synthetic_traffic_dataset(
    start_date: str = SIMULATION_START_DATE,
    end_date: str = SIMULATION_END_DATE,
    output_path: Optional[Path] = None,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Generates synthetic hourly traffic dataset for 20 segments across 12 months.

    Args:
        start_date: Start timestamp (e.g. '2024-01-01 00:00:00').
        end_date: End timestamp (e.g. '2024-12-31 23:00:00').
        output_path: Optional destination CSV path.
        seed: Random seed for reproducibility.

    Returns:
        Generated pandas DataFrame adhering strictly to CANONICAL_COLUMNS.
    """
    logger.info("Generating synthetic traffic telemetry from %s to %s", start_date, end_date)
    rng = np.random.default_rng(seed)

    # 1. Base Timestamp Grid (Hourly)
    timestamps = pd.date_range(start=start_date, end=end_date, freq="h", tz=None)
    n_hours = len(timestamps)
    logger.info("Total hours per segment: %d (Year total)", n_hours)

    # Precompute Calendar Attributes
    hours = timestamps.hour.values
    days_of_week = timestamps.dayofweek.values
    is_weekend = (days_of_week >= 5).astype(int)
    day_of_year = timestamps.dayofyear.values

    # US Minnesota Holidays
    us_holidays = holidays.US(years=int(timestamps[0].year), subdiv="MN")
    is_holiday = np.array([ts.date() in us_holidays for ts in timestamps], dtype=int)

    # 2. Weather Simulation (Twin Cities climate profile)
    # Seasonal temperature curve: peak ~26C in July (day 195), trough ~ -12C in Jan (day 20)
    base_temp = -12.0 + 36.0 * 0.5 * (1.0 - np.cos(2 * np.pi * (day_of_year - 20) / 365.25))
    # Diurnal variation: warmest around 15:00, coolest around 05:00
    diurnal_temp = 4.5 * np.sin(2 * np.pi * (hours - 9) / 24)
    temp_noise = rng.normal(0.0, 3.0, size=n_hours)
    temperature = np.round(base_temp + diurnal_temp + temp_noise, 1)

    # Precipitation: sporadic storm events (rain if temp >= 1, snow if temp < 1)
    precip_event_prob = 0.08  # ~8% of hours have precipitation
    has_precip = rng.random(size=n_hours) < precip_event_prob
    precip_intensity = rng.exponential(scale=2.5, size=n_hours) * has_precip

    rain_mm = np.where((temperature >= 1.0) & has_precip, np.round(precip_intensity, 1), 0.0)
    snow_mm = np.where((temperature < 1.0) & has_precip, np.round(precip_intensity * 0.8, 1), 0.0)

    # Weather Condition Categorization
    weather_main = []
    for t, r, s in zip(temperature, rain_mm, snow_mm):
        if s > 0:
            weather_main.append("Snow")
        elif r > 3.0:
            weather_main.append("Rain")
        elif r > 0.0:
            weather_main.append("Drizzle")
        elif t < -5.0 and rng.random() < 0.15:
            weather_main.append("Mist")
        elif rng.random() < 0.40:
            weather_main.append("Clouds")
        else:
            weather_main.append("Clear")
    weather_main = np.array(weather_main)

    # 3. Simulate Traffic Telemetry for Each Road Segment
    records = []

    for seg in SEGMENT_DEFINITIONS:
        seg_id = seg["segment_id"]
        seg_name = seg["name"]
        ff_speed = seg["free_flow"]
        length_km = seg["length_km"]
        lat = seg["lat"]
        lon = seg["lon"]
        capacity = seg["capacity"]
        am_weight = seg["am_weight"]
        pm_weight = seg["pm_weight"]

        # Base hourly volume curve (proportion of capacity)
        # Night baseline: 0.10 - 0.20
        # Midday baseline: 0.55 - 0.70
        hourly_curve = np.zeros(n_hours)

        for i, h in enumerate(hours):
            if 0 <= h <= 5:
                base = 0.10 + 0.05 * (h / 5.0)
            elif 6 <= h <= 9:  # AM Peak Window
                # Bell shape peaking at 8
                peak_factor = am_weight if is_weekend[i] == 0 and is_holiday[i] == 0 else 1.2
                base = 0.35 + 0.25 * peak_factor * np.exp(-0.5 * ((h - 8) / 1.0) ** 2)
            elif 10 <= h <= 15:  # Midday
                base = 0.55 + (0.15 if is_weekend[i] else 0.05)
            elif 16 <= h <= 19:  # PM Peak Window
                # Bell shape peaking at 17.5
                peak_factor = pm_weight if is_weekend[i] == 0 and is_holiday[i] == 0 else 1.3
                base = 0.40 + 0.30 * peak_factor * np.exp(-0.5 * ((h - 17.5) / 1.2) ** 2)
            else:  # Evening 20-23
                base = 0.45 - 0.08 * (h - 20)
            hourly_curve[i] = base

        # Modify by weekend and holiday factors
        weekend_mod = np.where(is_weekend == 1, 0.70, 1.0)
        holiday_mod = np.where(is_holiday == 1, 0.60, 1.0)
        vol_noise = rng.normal(1.0, 0.06, size=n_hours)

        sim_volume = hourly_curve * capacity * weekend_mod * holiday_mod * vol_noise
        sim_volume = np.clip(np.round(sim_volume), 80, capacity * 1.35).astype(int)

        # Volume-to-Capacity ratio
        v_c = sim_volume / float(capacity)

        # Greenshields-inspired speed-flow relationship:
        # Speed drops gracefully until v_c ~ 0.75, then drops sharply
        speed_factor = 1.0 - 0.75 * np.power(np.clip(v_c, 0.0, 1.25), 2.2)

        # Adverse Weather Speed Reduction:
        # Rain: up to 22% reduction for heavy rain
        rain_penalty = np.clip(rain_mm * 0.025, 0.0, 0.22)
        # Snow: up to 40% reduction for heavy snow
        snow_penalty = np.clip(snow_mm * 0.050, 0.0, 0.40)
        # Ice/Extreme Cold penalty: 5% when below -10C
        cold_penalty = np.where(temperature < -10.0, 0.05, 0.0)

        total_weather_factor = np.clip(1.0 - (rain_penalty + snow_penalty + cold_penalty), 0.55, 1.0)

        # Speed Stochastic Noise
        speed_noise = rng.normal(0.0, 2.5, size=n_hours)

        sim_speed = (ff_speed * speed_factor * total_weather_factor) + speed_noise
        # Physical bounds: minimum 8 km/h, maximum 104% free-flow speed
        sim_speed = np.clip(sim_speed, 8.0, ff_speed * 1.04)
        sim_speed = np.round(sim_speed, 1)

        # Segment DataFrame
        seg_df = pd.DataFrame({
            "timestamp": timestamps,
            "segment_id": seg_id,
            "segment_name": seg_name,
            "volume": sim_volume,
            "speed_kmh": sim_speed,
            "free_flow_speed": ff_speed,
            "segment_length_km": length_km,
            "temperature": temperature,
            "rain_mm": rain_mm,
            "snow_mm": snow_mm,
            "weather_main": weather_main,
            "lat": lat,
            "lon": lon,
        })
        records.append(seg_df)

    df_all = pd.concat(records, ignore_index=True)
    df_all = df_all.sort_values(by=["segment_id", "timestamp"]).reset_index(drop=True)

    # Save to disk if requested
    if output_path:
        ensure_directory(output_path.parent)
        df_all.to_csv(output_path, index=False)
        logger.info("Successfully exported synthetic dataset to %s (%d rows)", output_path, len(df_all))

    return df_all


if __name__ == "__main__":
    out_file = RAW_DATA_DIR / "synthetic_traffic_raw.csv"
    generate_synthetic_traffic_dataset(output_path=out_file)
