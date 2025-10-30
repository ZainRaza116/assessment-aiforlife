from datetime import datetime, timedelta, timezone, date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.models.base import Base
from src.models.event import Event
from src.services.plan_engine import generate_daily_plan


def setup_db():
	engine = create_engine("sqlite+pysqlite:///:memory:", future=True, connect_args={"check_same_thread": False})
	Base.metadata.create_all(engine)
	Session = sessionmaker(bind=engine)
	return Session(), engine


def test_plan_rules_basic():
	db, engine = setup_db()
	Base.metadata.create_all(engine)  # Ensure tables are created
	
	user_id = "u-1"
	plan_date = date(2024, 1, 1)
	base_ts = datetime.combine(plan_date, datetime.min.time(), tzinfo=timezone.utc)
	
	# 5 coughs to trigger rescue inhaler advice
	for i in range(5):
		event = Event(user_id=user_id, source_id="s", event_id=f"e{i}", type="cough", ts=base_ts + timedelta(hours=12), payload={})
		db.add(event)
	
	# no medication event => controller med advice
	# poor sleep => sleep target
	db.add(Event(user_id=user_id, source_id="s", event_id="sleep1", type="sleep", ts=base_ts + timedelta(hours=10), payload={"duration_hours": 6}))
	
	# high AQI env
	db.add(Event(user_id=user_id, source_id="s", event_id="env1", type="env", ts=base_ts + timedelta(hours=10), payload={"aqi": 120}))
	
	db.commit()
	
	# Print all events for debugging
	print("DEBUG: Database contents:")
	for event in db.query(Event).all():
		print(f"  {event.type} at {event.ts}")

	# Generate plan for this specific date
	plan = generate_daily_plan(db, user_id, plan_date)
	assert plan["confidence"] in {"medium", "high"}
	assert any("rescue" in a["action"].lower() for a in plan["actions"])  # cough rule
	assert any("controller" in a["action"].lower() for a in plan["actions"])  # medication rule
	assert any("sleep" in a["action"].lower() for a in plan["actions"])  # sleep rule
	assert any("aqi" in r.lower() for r in plan["rationale"])  # env rationale
