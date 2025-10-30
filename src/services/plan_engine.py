from datetime import datetime, timedelta, timezone, date
from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from src.models.event import Event


def generate_daily_plan(db: Session, user_id: str, plan_date: date) -> dict:
	# fetch last 24h events up to end of plan_date UTC
	end_dt = datetime.combine(plan_date, datetime.max.time(), tzinfo=timezone.utc)
	start_dt = end_dt - timedelta(hours=24)
	
	print(f"DEBUG: Looking for events between {start_dt} and {end_dt}")

	# First, let's find all events regardless of timing
	all_events = db.execute(select(Event)).scalars().all()
	print(f"DEBUG: Total events in DB: {len(all_events)}")
	for e in all_events:
		print(f"DEBUG: Found event: type={e.type}, ts={e.ts}, user={e.user_id}")
	
	# Now query with time constraints
	events = db.execute(
		select(Event).where(
			and_(Event.user_id == user_id, 
			     Event.ts >= start_dt, 
			     Event.ts <= end_dt,
			     Event.type.in_(["cough", "medication", "sleep", "activity", "env"]))
		)
	).scalars().all()

	print(f"DEBUG: Found {len(events)} events in time range")
	for e in events:
		print(f"Event: type={e.type}, ts={e.ts}")

	# Simple rules
	actions: list[dict] = []
	rationales: list[str] = []
	signals = 0

	# Cough frequency
	coughs = [e for e in events if e.type == "cough"]
	print(f"DEBUG: Found {len(coughs)} cough events")
	if len(coughs) >= 5:
		actions.append({
			"priority": 1,
			"action": "Have rescue inhaler accessible and consider 2 puffs if wheezy",
			"timing": "as needed",
		})
		rationales.append(f"{len(coughs)} cough events in last 24h")
		signals += 1

	# Medication usage
	meds = [e for e in events if e.type == "medication"]
	if not meds:
		actions.append({
			"priority": 2,
			"action": "Take controller medication in the morning",
			"timing": "morning",
		})
		rationales.append("No controller medication logged in last 24h")
		signals += 1

	# Sleep duration
	sleep = [e for e in events if e.type == "sleep"]
	if sleep:
		# expect payload has duration_hours
		durations = [float(e.payload.get("duration_hours", 0)) for e in sleep]
		avg = sum(durations) / max(1, len(durations))
		if avg < 7.0:
			actions.append({
				"priority": 3,
				"action": "Target at least 7.5 hours of sleep tonight",
				"timing": "tonight",
			})
			rationales.append(f"Average sleep {avg:.1f}h < 7h in last 24h")
			signals += 1

	# Hydration guardrail based on activity
	activity = [e for e in events if e.type == "activity"]
	if activity:
		actions.append({
			"priority": 4,
			"action": "Drink water before and after activity",
			"timing": "today",
		})
		rationales.append("Activity detected in last 24h")
		signals += 1

	# Environment AQI
	env = [e for e in events if e.type == "env"]
	if env:
		aqi_vals = [int(e.payload.get("aqi", 0)) for e in env]
		max_aqi = max(aqi_vals) if aqi_vals else 0
		if max_aqi >= 100:
			actions.append({
				"priority": 5,
				"action": "Reduce outdoor activity if AQI is high; prefer indoor",
				"timing": "today",
			})
			rationales.append(f"High AQI observed: {max_aqi}")
			signals += 1

	print("DEBUG before capping:")
	print(f"Actions: {actions}")
	print(f"Signals: {signals}")
	
	# Cap actions 3-5
	actions = sorted(actions, key=lambda a: a["priority"])[:5]

	print("DEBUG after capping:")
	print(f"Actions: {actions}")
	
	confidence = "low" 
	if signals >= 2:  # Lower threshold for high confidence
		confidence = "high"
	elif signals == 1:  # Lower threshold for medium confidence
		confidence = "medium"

	return {
		"date": str(plan_date),
		"actions": actions,
		"rationale": rationales,
		"confidence": confidence,
	}
