from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from jose import jwt

from src.core.config import settings

ALGORITHM = "HS256"


def create_access_token(subject: str, role: str, expires_minutes: Optional[int] = None) -> str:
	exp_minutes = expires_minutes or settings.access_token_exp_minutes
	exp = datetime.now(timezone.utc) + timedelta(minutes=exp_minutes)
	to_encode: dict[str, Any] = {"sub": subject, "role": role, "exp": exp}
	return jwt.encode(to_encode, settings.secret_key, algorithm=ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
	return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
