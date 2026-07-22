from __future__ import annotations

import os
from collections.abc import Generator

from sqlalchemy import event
from sqlmodel import Session, create_engine

DATABASE_URL = os.getenv("SCOUT_DATABASE_URL", "sqlite:///./scout.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30},
)


@event.listens_for(engine, "connect")
def configure_sqlite(connection, _record) -> None:
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA busy_timeout=30000")
    cursor.close()


with engine.connect() as connection:
    connection.exec_driver_sql("PRAGMA journal_mode=WAL")


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
