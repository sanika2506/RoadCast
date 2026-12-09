"""Utility module for RoadCast.

Provides centralized logging, performance timing, directory management,
and shared helper transformations.
"""

import contextlib
import logging
import sys
import time
from pathlib import Path
from typing import Generator, Optional

from src.config import CONGESTION_THRESHOLDS, CONGESTION_CLASSES


def setup_logger(
    name: str = "roadcast",
    level: int = logging.INFO,
    log_format: Optional[str] = None,
) -> logging.Logger:
    """Configures and returns a standardized logger instance.

    Args:
        name: Name of the logger (typically __name__).
        level: Logging level (e.g. logging.INFO).
        log_format: Custom log format string.

    Returns:
        Configured logging.Logger.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(level)
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        fmt = (
            log_format
            or "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s"
        )
        formatter = logging.Formatter(fmt=fmt, datefmt="%Y-%m-%d %H:%M:%S")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
    return logger


logger = setup_logger("roadcast.utils")


def ensure_directory(path: Path) -> Path:
    """Ensures a directory exists, creating parents if necessary.

    Args:
        path: Path object representing directory.

    Returns:
        The verified Path object.
    """
    path.mkdir(parents=True, exist_ok=True)
    return path


@contextlib.contextmanager
def timer(description: str = "Operation") -> Generator[None, None, None]:
    """Context manager for profiling execution time of critical code blocks.

    Args:
        description: Informative label for the timed block.
    """
    start_time = time.perf_counter()
    logger.info("Starting: %s", description)
    try:
        yield
    finally:
        elapsed = time.perf_counter() - start_time
        logger.info("Completed: %s in %.3f seconds", description, elapsed)


def speed_ratio_to_congestion_class(ratio: float) -> str:
    """Maps a speed-to-free-flow ratio to its congestion category.

    Args:
        ratio: speed_kmh / free_flow_speed.

    Returns:
        One of 'Low', 'Moderate', 'High', 'Severe'.
    """
    if ratio >= CONGESTION_THRESHOLDS["Low"][0]:
        return "Low"
    elif ratio >= CONGESTION_THRESHOLDS["Moderate"][0]:
        return "Moderate"
    elif ratio >= CONGESTION_THRESHOLDS["High"][0]:
        return "High"
    else:
        return "Severe"
