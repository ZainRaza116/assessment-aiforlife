from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, JSON, Index, Date as SqlDate
from datetime import date as py_date
from src.models.base import Base, TimestampMixin


class Plan(Base, TimestampMixin):
	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	user_id: Mapped[str] = mapped_column(String(36), index=True)
	date: Mapped[py_date] = mapped_column(SqlDate, index=True)  # UTC date
	actions: Mapped[list] = mapped_column(JSON)  # list of actions
	rationale: Mapped[list] = mapped_column(JSON)  # list of rationales
	confidence: Mapped[str] = mapped_column(String(8))  # low|medium|high

	__table_args__ = (
		Index("ux_plan_user_date", "user_id", "date", unique=True),
	)
