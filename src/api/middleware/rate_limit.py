import time
from typing import Dict, Tuple
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from src.core.config import settings


class SimpleRateLimiter(BaseHTTPMiddleware):
	def __init__(self, app, limit_per_minute: int | None = None):
		super().__init__(app)
		self.limit = limit_per_minute or settings.rate_limit_per_minute
		self._buckets: Dict[str, Tuple[int, float]] = {}

	async def dispatch(self, request: Request, call_next):
		key = self._key_for_request(request)
		now = time.time()
		count, window_start = self._buckets.get(key, (0, now))
		if now - window_start >= 60:
			count = 0
			window_start = now
		count += 1
		self._buckets[key] = (count, window_start)
		if count > self.limit:
			raise HTTPException(status_code=429, detail="Rate limit exceeded")
		response = await call_next(request)
		return response

	def _key_for_request(self, request: Request) -> str:
		auth = request.headers.get("authorization", "")
		if auth.startswith("Bearer "):
			return auth[7:15]  # coarse key slice; avoids storing full token
		return request.client.host if request.client else "anonymous"
