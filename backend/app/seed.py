"""Create the schema and upsert the packaged traffic snapshot into PostgreSQL."""

import json
import logging

from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert

from .database import get_engine
from .models import Base, Corridor, HourlyAnalytics
from .traffic_profiles import SNAPSHOT

logger = logging.getLogger(__name__)


def seed() -> None:
    """Seed the complete catalog atomically, preserving corridor IDs and saved commutes."""
    profiles = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    with get_engine().begin() as connection:
        connection.execute(text("SELECT pg_advisory_xact_lock(726237281)"))
        Base.metadata.create_all(connection)
        for profile in profiles:
            values = {key: value for key, value in profile.items() if key != "hourly"}
            corridor = insert(Corridor).values(**values)
            corridor_id = connection.scalar(
                corridor.on_conflict_do_update(
                    index_elements=[Corridor.source_key],
                    set_={key: corridor.excluded[key] for key in values if key != "source_key"},
                ).returning(Corridor.id)
            )
            hourly = insert(HourlyAnalytics).values(
                [dict(row, corridor_id=corridor_id) for row in profile["hourly"]]
            )
            connection.execute(hourly.on_conflict_do_update(
                index_elements=[HourlyAnalytics.corridor_id, HourlyAnalytics.hour_of_day],
                set_={
                    "avg_travel_time_mins": hourly.excluded.avg_travel_time_mins,
                    "buffer_time_mins": hourly.excluded.buffer_time_mins,
                },
            ))
    logger.info("Seeded %d corridor profiles.", len(profiles))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    seed()
