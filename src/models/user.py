from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String
from src.models.base import Base, TimestampMixin


class User(Base, TimestampMixin):
	id: Mapped[str] = mapped_column(String(36), primary_key=True)  # uuid string
	role: Mapped[str] = mapped_column(String(16), default="user")
	# store minimal PII; avoid names/emails for assessment scope
