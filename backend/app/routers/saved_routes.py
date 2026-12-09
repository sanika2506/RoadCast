"""Manage saved commutes scoped to the holder of a browser-generated key."""

from hashlib import sha256
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Response
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from ..database import Database
from ..models import Corridor, SavedRoute
from ..schemas import SavedRouteRequest, SavedRouteResponse

router = APIRouter(prefix="/saved-routes", tags=["Saved commutes"])


def get_owner_hash(x_commute_key: Annotated[str, Header(pattern=r"^[a-f0-9]{64}$")]) -> str:
    return sha256(x_commute_key.encode("ascii")).hexdigest()


OwnerHash = Annotated[str, Depends(get_owner_hash)]


def save_commute(db: Database, route: SavedRoute) -> SavedRouteResponse:
    try:
        db.flush()
        saved = SavedRouteResponse.model_validate(route)
        db.commit()
        return saved
    except IntegrityError as error:
        db.rollback()
        if getattr(error.orig, "pgcode", None) == "23503":
            raise HTTPException(status_code=404, detail="Corridor not found.") from error
        raise


@router.get("", response_model=list[SavedRouteResponse])
def list_saved_routes(db: Database, owner: OwnerHash) -> list[SavedRoute]:
    query = select(SavedRoute).where(SavedRoute.owner_key_hash == owner).order_by(SavedRoute.id.desc())
    return list(db.scalars(query))


@router.post("", response_model=SavedRouteResponse, status_code=201)
def create_saved_route(payload: SavedRouteRequest, db: Database, owner: OwnerHash) -> SavedRouteResponse:
    corridor = db.get(Corridor, payload.corridor_id)
    if corridor is None:
        raise HTTPException(status_code=404, detail="Corridor not found.")
    route = SavedRoute(**payload.model_dump(), owner_key_hash=owner, corridor=corridor)
    db.add(route)
    return save_commute(db, route)


@router.put("/{route_id}", response_model=SavedRouteResponse)
def update_saved_route(
    route_id: int, payload: SavedRouteRequest, db: Database, owner: OwnerHash
) -> SavedRouteResponse:
    route = db.scalar(
        select(SavedRoute)
        .where(SavedRoute.id == route_id, SavedRoute.owner_key_hash == owner)
        .with_for_update(of=SavedRoute)
    )
    if route is None:
        raise HTTPException(status_code=404, detail="Saved commute not found.")
    corridor = db.get(Corridor, payload.corridor_id)
    if corridor is None:
        raise HTTPException(status_code=404, detail="Corridor not found.")
    route.user_label = payload.user_label
    route.corridor = corridor
    route.preferred_departure_hour = payload.preferred_departure_hour
    route.notes = payload.notes
    return save_commute(db, route)


@router.delete("/{route_id}", status_code=204)
def delete_saved_route(route_id: int, db: Database, owner: OwnerHash) -> Response:
    query = delete(SavedRoute).where(SavedRoute.id == route_id, SavedRoute.owner_key_hash == owner)
    if db.execute(query).rowcount == 0:
        raise HTTPException(status_code=404, detail="Saved commute not found.")
    db.commit()
    return Response(status_code=204)
