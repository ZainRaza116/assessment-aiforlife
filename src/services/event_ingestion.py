from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from typing import Sequence

from src.models.event import Event
from src.api.v1.schemas.events import EventIn


def ingest_events(db: Session, items: Sequence[EventIn]) -> dict:
	if not items:
		return {"inserted": 0, "duplicates": 0}

	stmt = insert(Event.__table__).values(
		[
			{
				"user_id": e.user_id,
				"source_id": e.source_id,
				"event_id": e.event_id,
				"type": e.type,
				"ts": e.ts,
				"payload": e.payload,
			}
			for e in items
		]
	)
	stmt = stmt.on_conflict_do_nothing(index_elements=["user_id", "source_id", "event_id"]).returning(Event.id)
	result = db.execute(stmt)
	rows = result.fetchall()
	db.commit()
	inserted = len(rows)
	duplicates = max(0, len(items) - inserted)
	return {"inserted": inserted, "duplicates": duplicates}
