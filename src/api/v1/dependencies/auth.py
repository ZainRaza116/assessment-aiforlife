from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from src.core.security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/token")


class CurrentUser:
	def __init__(self, user_id: str, role: str):
		self.user_id = user_id
		self.role = role


def get_current_user(token: str = Depends(oauth2_scheme)) -> CurrentUser:
	try:
		payload = decode_token(token)
		sub = payload.get("sub")
		role = payload.get("role", "user")
		if not sub:
			raise ValueError("Missing subject")
		return CurrentUser(user_id=sub, role=role)
	except Exception:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


def require_role(required: str):
	def _dep(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
		if user.role != required:
			raise HTTPException(status_code=403, detail="Insufficient role")
		return user
	return _dep
