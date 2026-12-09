"""Read the corridor catalog and daily reliability profiles."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from ..database import Database
from ..models import Corridor, HourlyAnalytics
from ..schemas import CorridorResponse, HourlyResponse

router = APIRouter(prefix="/corridors", tags=["Corridors"])


@router.get("", response_model=list[CorridorResponse])
def list_corridors(db: Database) -> list[Corridor]:
    return list(db.scalars(select(Corridor).order_by(Corridor.id)))


@router.get("/{corridor_id}/analytics", response_model=list[HourlyResponse])
def get_analytics(corridor_id: int, db: Database) -> list[HourlyAnalytics]:
    if db.get(Corridor, corridor_id) is None:
        raise HTTPException(status_code=404, detail="Corridor not found.")
    query = (
        select(HourlyAnalytics)
        .where(HourlyAnalytics.corridor_id == corridor_id)
        .order_by(HourlyAnalytics.hour_of_day)
    )
    return list(db.scalars(query))
