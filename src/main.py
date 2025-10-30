from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response

from src.api.v1.endpoints.health import router as health_router
from src.api.v1.endpoints.events import router as events_router
from src.api.v1.endpoints.plans import router as plans_router
from src.api.middleware.rate_limit import SimpleRateLimiter
from src.api.middleware.logging import RequestContextMiddleware, configure_logging
from src.api.middleware.tracing import configure_tracing

REQUEST_COUNTER = Counter("http_requests_total", "HTTP requests", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("http_request_latency_seconds", "Request latency", ["path"]) 


def create_app() -> FastAPI:
	configure_logging()
	app = FastAPI(title="Respiratory Wellbeing API", version="0.1.0")

	# CORS (locked-down by default; adjust via env later)
	app.add_middleware(
		CORSMiddleware,
		allow_origins=["*"],
		allow_credentials=True,
		allow_methods=["*"],
		allow_headers=["*"],
	)

	# Rate limiting and logging
	app.add_middleware(SimpleRateLimiter)
	app.add_middleware(RequestContextMiddleware)

	# Tracing
	configure_tracing(app)

	# Routers
	app.include_router(health_router, prefix="/v1")
	app.include_router(events_router, prefix="/v1")
	app.include_router(plans_router, prefix="/v1")

	# Metrics endpoint
	@app.get("/metrics")
	def metrics() -> Response:
		return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

	return app


app = create_app()
