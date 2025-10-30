"""Seed script to create test user and sample events."""
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import inspect
from sqlalchemy import text
from datetime import datetime, timedelta, timezone
from src.core.database import SessionLocal
from src.models.user import User
from src.models.event import Event
from src.core.security import create_access_token

def seed():
        db: Session = SessionLocal()
        try:
                user_id = "11111111-1111-1111-1111-111111111111"
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                        user = User(id=user_id, role="user")
                        db.add(user)
                        db.commit()
                        print(f"Created user {user_id}")
                # Sample events from last 24h
                now = datetime.now(timezone.utc)
                events = [
                        Event(
                                user_id=user_id,
                                source_id="ios-watch",
                                event_id="e1",
                                type="cough",
                                ts=now - timedelta(hours=2),
                                payload={"intensity": 2},
                        ),
                        Event(
                                user_id=user_id,
                                source_id="ios-watch",
                                event_id="e2",
                                type="cough",
                                ts=now - timedelta(hours=1),
                                payload={"intensity": 3},
                        ),
                        Event(
                                user_id=user_id,
                                source_id="ios-watch",
                                event_id="e3",
                                type="sleep",
                                ts=now - timedelta(hours=12),
                                payload={"duration_hours": 6.5},
                        ),
                        Event(
                                user_id=user_id,
                                source_id="ios-watch",
                                event_id="e4",
                                type="activity",
                                ts=now - timedelta(hours=8),
                                payload={"minutes": 30},
                        ),
                        Event(
                                user_id=user_id,
                                source_id="ios-watch",
                                event_id="e5",
                                type="env",
                                ts=now - timedelta(hours=3),
                                payload={"aqi": 85, "ozone": 0.05},
                        ),
                ]
                # Determine which events are missing and insert only those (idempotent)
                event_ids = [e.event_id for e in events]
                existing_rows = (
                        db.query(Event.event_id)
                        .filter(Event.user_id == user_id, Event.event_id.in_(event_ids))
                        .all()
                )
                existing_ids = {r[0] for r in existing_rows}
                missing = [e for e in events if e.event_id not in existing_ids]
                if not missing:
                        print(f"All {len(events)} events already present; skipping insert")
                else:
                        # Insert each missing event using ON CONFLICT DO NOTHING for safety
                        for e in missing:
                                try:
                                        stmt = text(
                                                "INSERT INTO event (user_id, source_id, event_id, type, ts, payload) VALUES (:user_id, :source_id, :event_id, :type, :ts, :payload) ON CONFLICT (user_id, source_id, event_id) DO NOTHING"
                                        )
                                        db.execute(
                                                stmt,
                                                {
                                                        "user_id": e.user_id,
                                                        "source_id": e.source_id,
                                                        "event_id": e.event_id,
                                                        "type": e.type,
                                                        "ts": e.ts,
                                                        "payload": e.payload,
                                                },
                                        )
                                except Exception:
                                        # ignore individual insert errors and continue
                                        db.rollback()
                        try:
                                db.commit()
                                print(f"Inserted {len(missing)} new events; {len(events)-len(missing)} were already present")
                        except Exception:
                                db.rollback()
                                print("Insert failed during commit; some events may already exist")
                # Print JWT for testing
                token = create_access_token(user_id, "user")
                print(f"\nTest JWT:\n{token}\n")
        finally:
                db.close()

if __name__ == "__main__":
        seed()