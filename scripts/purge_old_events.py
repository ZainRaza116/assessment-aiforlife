"""Purge events older than configured retention days.

Usage:
    python scripts/purge_old_events.py

This script is intended to be run as a scheduled job (cron / CloudWatch Events).
"""
from datetime import datetime, timezone, timedelta
from src.core.database import SessionLocal
from src.core.config import settings
from src.models.event import Event


def purge():
    db = SessionLocal()
    try:
        days = settings.data_retention_days
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        # Delete events older than cutoff
        deleted = db.query(Event).filter(Event.ts < cutoff).delete(synchronize_session=False)
        db.commit()
        print(f"Purged {deleted} events older than {days} days (before {cutoff.isoformat()})")
    except Exception as e:
        db.rollback()
        print(f"Purge failed: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    purge()
