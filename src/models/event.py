from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, JSON, Index
from src.models.base import Base, TimestampMixin


class Event(Base, TimestampMixin):
	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	user_id: Mapped[str] = mapped_column(String(36), index=True)
	source_id: Mapped[str] = mapped_column(String(64))
	event_id: Mapped[str] = mapped_column(String(36))
	type: Mapped[str] = mapped_column(String(16))
	ts: Mapped[DateTime] = mapped_column(DateTime(timezone=True), index=True)
	payload: Mapped[dict] = mapped_column(JSON)

	__table_args__ = (
		Index("ux_event_user_source_event", "user_id", "source_id", "event_id", unique=True),
	)
