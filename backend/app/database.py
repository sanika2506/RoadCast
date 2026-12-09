"""Configure the PostgreSQL engine and request-scoped sessions."""

import os
from collections.abc import Iterator
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


@lru_cache
def get_engine() -> Engine:
    """Open a connection pool for the configured server."""
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("Set DATABASE_URL to your PostgreSQL connection string.")
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return create_engine(url, pool_pre_ping=True, pool_size=5, max_overflow=5)


def get_session() -> Iterator[Session]:
    """Close the session and release its connection after each request."""
    with Session(get_engine()) as session:
        yield session


Database = Annotated[Session, Depends(get_session)]
