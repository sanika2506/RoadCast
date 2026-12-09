"""Validate incoming commute edits and serialize analytics responses."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class CorridorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    origin_lat: float
    origin_lng: float
    dest_lat: float
    dest_lng: float
    route_coordinates: list[tuple[float, float]]
    distance_km: float
    reliability_score: int
    congestion_level: Literal["Low", "Moderate", "High"]


class HourlyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    hour_of_day: int
    avg_travel_time_mins: float
    buffer_time_mins: float


class SavedRouteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_label: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    corridor_id: Annotated[int, Field(strict=True, ge=1)]
    preferred_departure_hour: Annotated[int, Field(strict=True, ge=0, le=23)]
    notes: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] | None = None


class SavedRouteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_label: str
    corridor_id: int
    preferred_departure_hour: int
    notes: str | None
    created_at: datetime
    corridor: CorridorResponse
