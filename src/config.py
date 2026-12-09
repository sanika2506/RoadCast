"""Configuration module for RoadCast.

Contains all global paths, feature specifications, threshold cutoffs,
statistical definitions, and hyperparameters across the platform.
"""

from pathlib import Path
from typing import Dict, List, Tuple

# Base Project Paths (relative to project root)
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
DATA_DIR: Path = PROJECT_ROOT / "data"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
MODELS_DIR: Path = PROJECT_ROOT / "models"
REPORTS_DIR: Path = PROJECT_ROOT / "reports"
FIGURES_DIR: Path = REPORTS_DIR / "figures"
NOTEBOOKS_DIR: Path = PROJECT_ROOT / "notebooks"

# Data Files
RAW_DATA_CSV: Path = RAW_DATA_DIR / "Metro_Interstate_Traffic_Volume.csv"
CLEAN_PARQUET_PATH: Path = PROCESSED_DATA_DIR / "traffic_clean.parquet"
SQLITE_DB_PATH: Path = PROCESSED_DATA_DIR / "roadcast.db"
SQLITE_URI: str = f"sqlite:///{SQLITE_DB_PATH.as_posix()}"
SQLITE_TABLE_NAME: str = "traffic"

# Model Serialization Paths
REGRESSION_MODEL_PATH: Path = MODELS_DIR / "speed_regressor.joblib"
CLASSIFICATION_MODEL_PATH: Path = MODELS_DIR / "congestion_classifier.joblib"
FEATURE_METADATA_PATH: Path = MODELS_DIR / "feature_metadata.joblib"
METRICS_JSON_PATH: Path = REPORTS_DIR / "metrics.json"
MODEL_COMPARISON_CSV_PATH: Path = REPORTS_DIR / "model_comparison.csv"
RELIABILITY_CSV_PATH: Path = REPORTS_DIR / "reliability.csv"
STATS_SUMMARY_MD_PATH: Path = REPORTS_DIR / "stats_summary.md"

# Global Random State
RANDOM_SEED: int = 42

# Canonical Telemetry Schema
CANONICAL_COLUMNS: List[str] = [
    "timestamp",
    "segment_id",
    "segment_name",
    "volume",
    "speed_kmh",
    "free_flow_speed",
    "segment_length_km",
    "temperature",
    "rain_mm",
    "snow_mm",
    "weather_main",
    "lat",
    "lon",
]

# Congestion Level Ratio Cutoffs (speed / free_flow_speed)
# Ratio >= 0.85 -> Low
# 0.65 <= Ratio < 0.85 -> Moderate
# 0.40 <= Ratio < 0.65 -> High
# Ratio < 0.40 -> Severe
CONGESTION_THRESHOLDS: Dict[str, Tuple[float, float]] = {
    "Low": (0.85, float("inf")),
    "Moderate": (0.65, 0.85),
    "High": (0.40, 0.65),
    "Severe": (0.00, 0.40),
}

CONGESTION_CLASSES: List[str] = ["Low", "Moderate", "High", "Severe"]

# Congestion UI Palette
CONGESTION_COLORS: Dict[str, str] = {
    "Low": "#10B981",       # Emerald Green
    "Moderate": "#F59E0B",  # Amber Yellow
    "High": "#F97316",      # Bright Orange
    "Severe": "#EF4444",    # Crimson Red
}

# Operational Time Windows (Hours of Day, 0-23)
PEAK_PERIOD_WINDOWS: Dict[str, List[int]] = {
    "AM Peak": [7, 8, 9],
    "Midday": [10, 11, 12, 13, 14, 15],
    "PM Peak": [16, 17, 18, 19],
    "Night": [20, 21, 22, 23, 0, 1, 2, 3, 4, 5, 6],
}

# Time-Series Chronological Train / Val / Test Split Dates
SIMULATION_START_DATE: str = "2024-01-01 00:00:00"
SIMULATION_END_DATE: str = "2024-12-31 23:00:00"
TRAIN_SPLIT_END: str = "2024-09-30 23:00:00"      # Months 1-9 (75%)
VAL_SPLIT_END: str = "2024-11-15 23:00:00"        # 1.5 Months (12.5%)
TEST_SPLIT_START: str = "2024-11-16 00:00:00"     # 1.5 Months (12.5%)

# Cross-Validation
N_TIME_SERIES_SPLITS: int = 5

# Lag and Rolling Window Specifications (in hours)
LAG_HOURS: List[int] = [1, 2, 24, 168]
ROLLING_HOURS: List[int] = [3, 24]

# Quality Checks & Physical Bounds
MIN_SPEED_KMH: float = 1.0
MAX_SPEED_KMH: float = 150.0
MIN_VOLUME: float = 0.0
MAX_VOLUME: float = 15000.0
MAX_INTERPOLATION_GAP_HOURS: int = 3
OUTLIER_IQR_FACTOR: float = 1.5
