import structlog
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request


logger = structlog.get_logger()


def _mask_token(token: str | None) -> str | None:
	if not token:
		return None
	# Show only first 4 and last 4 characters to avoid leaking full token in logs
	if len(token) <= 12:
		return "****"
	return f"{token[:4]}...{token[-4:]}"


def _mask_user_id(user_id: str | None) -> str | None:
	if not user_id:
		return None
	# Keep only last 8 characters for traceability but mask the rest
	if len(user_id) <= 8:
		return "****"
	return f"****{user_id[-8:]}"


class RequestContextMiddleware(BaseHTTPMiddleware):
	async def dispatch(self, request: Request, call_next):
		req_id = request.headers.get("x-request-id") or str(uuid.uuid4())
		structlog.contextvars.clear_contextvars()
		# Mask any Authorization bearer token for logs
		auth = request.headers.get("authorization")
		masked_token = None
		if auth and auth.startswith("Bearer "):
			masked_token = _mask_token(auth.split(" ", 1)[1])

		# Optional: mask a user id header if present (some clients send x-user-id)
		raw_user = request.headers.get("x-user-id")
		masked_user = _mask_user_id(raw_user)

		structlog.contextvars.bind_contextvars(
			request_id=req_id, path=request.url.path, token=masked_token, user=masked_user
		)
		response = await call_next(request)
		response.headers["x-request-id"] = req_id
		return response


def configure_logging() -> None:
	structlog.configure(
		processors=[
			structlog.contextvars.merge_contextvars,
			structlog.processors.add_log_level,
			structlog.processors.TimeStamper(fmt="iso"),
			structlog.processors.JSONRenderer(),
		],
		wrapper_class=structlog.make_filtering_bound_logger(20),
		cache_logger_on_first_use=True,
	)
