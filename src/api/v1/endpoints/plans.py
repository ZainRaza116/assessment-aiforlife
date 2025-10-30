from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from src.api.v1.dependencies.auth import get_current_user, CurrentUser
from src.core.database import get_db
from src.services.plan_engine import generate_daily_plan

router = APIRouter(prefix="/plan", tags=["plan"])


@router.get("/today")
def get_today_plan(user: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
	utc_today = datetime.now(timezone.utc).date()
	plan = generate_daily_plan(db, user.user_id, utc_today)
	return plan
