from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datetime import datetime, timezone

from src.models.base import Base
from src.services.event_ingestion import ingest_events
from src.api.v1.schemas.events import EventIn


def make_test_db():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)


def test_ingest_counts():
    SessionLocal = make_test_db()
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        evt = EventIn(
            user_id="11111111-1111-1111-1111-111111111111",
            source_id="test-src",
            event_id="evt-1",
            type="activity",
            ts=now,
            payload={"minutes": 10},
        )

        # First insert
        res1 = ingest_events(db, [evt])
        assert res1["inserted"] == 1
        assert res1["duplicates"] == 0

        # Second insert same event should be duplicate
        res2 = ingest_events(db, [evt])
        assert res2["inserted"] == 0
        assert res2["duplicates"] == 1

        # Batch with one new and one duplicate
        evt2 = EventIn(
            user_id="11111111-1111-1111-1111-111111111111",
            source_id="test-src",
            event_id="evt-2",
            type="activity",
            ts=now,
            payload={"minutes": 5},
        )
        res3 = ingest_events(db, [evt, evt2])
        # evt is duplicate, evt2 is new
        assert res3["inserted"] == 1
        assert res3["duplicates"] == 1
    finally:
        db.close()
