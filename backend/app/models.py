"""PostgreSQL tables for the corridor catalog, hourly profiles and saved commutes."""

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Corridor(Base):
    __tablename__ = "corridors"
    __table_args__ = (
        CheckConstraint("distance_km > 0"),
        CheckConstraint("reliability_score BETWEEN 0 AND 100"),
        CheckConstraint("congestion_level IN ('Low', 'Moderate', 'High')"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    source_key: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(150))
    origin_lat: Mapped[float]
    origin_lng: Mapped[float]
    dest_lat: Mapped[float]
    dest_lng: Mapped[float]
    route_coordinates: Mapped[list[list[float]]] = mapped_column(JSONB)
    distance_km: Mapped[float]
    reliability_score: Mapped[int]
    congestion_level: Mapped[str] = mapped_column(String(20))


class HourlyAnalytics(Base):
    __tablename__ = "hourly_analytics"
    __table_args__ = (
        UniqueConstraint("corridor_id", "hour_of_day"),
        CheckConstraint("hour_of_day BETWEEN 0 AND 23"),
        CheckConstraint("avg_travel_time_mins > 0"),
        CheckConstraint("buffer_time_mins >= 0"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    corridor_id: Mapped[int] = mapped_column(ForeignKey("corridors.id", ondelete="CASCADE"))
    hour_of_day: Mapped[int]
    avg_travel_time_mins: Mapped[float]
    buffer_time_mins: Mapped[float]


class SavedRoute(Base):
    __tablename__ = "saved_routes"
    __table_args__ = (CheckConstraint("preferred_departure_hour BETWEEN 0 AND 23"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_key_hash: Mapped[str] = mapped_column(String(64), index=True)
    user_label: Mapped[str] = mapped_column(String(100))
    corridor_id: Mapped[int] = mapped_column(
        ForeignKey("corridors.id", ondelete="CASCADE"), index=True
    )
    preferred_departure_hour: Mapped[int]
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    corridor: Mapped[Corridor] = relationship(lazy="joined")
