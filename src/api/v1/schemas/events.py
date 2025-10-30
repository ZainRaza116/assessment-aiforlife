from typing import Literal, Any
from pydantic import BaseModel, Field
from datetime import datetime


EventType = Literal["cough", "medication", "sleep", "activity", "env"]


class EventIn(BaseModel):
	user_id: str
	source_id: str
	event_id: str
	type: EventType
	ts: datetime
	payload: dict[str, Any] = Field(default_factory=dict)


class EventsBatchIn(BaseModel):
	events: list[EventIn] = Field(max_length=500)
