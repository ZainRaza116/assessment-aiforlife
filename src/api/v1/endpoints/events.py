from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.api.v1.schemas.events import EventsBatchIn
from src.api.v1.dependencies.auth import get_current_user, CurrentUser
from src.core.database import get_db
from src.services.event_ingestion import ingest_events

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", status_code=202)
def post_events(
	payload: EventsBatchIn,
	user: CurrentUser = Depends(get_current_user),
	db: Session = Depends(get_db),
) -> dict:
	# Ensure all events belong to caller
	for e in payload.events:
		if e.user_id != user.user_id:
			raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User mismatch")

	res = ingest_events(db, payload.events)
	return {"status": "accepted", **res}
