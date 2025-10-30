from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from src.core.config import settings


def configure_tracing(app) -> None:
	provider = TracerProvider(resource=Resource.create({"service.name": "respiratory-backend"}))
	trace.set_tracer_provider(provider)
	if settings.otel_exporter_otlp_endpoint:
		exporter = OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint)
		provider.add_span_processor(BatchSpanProcessor(exporter))
	FastAPIInstrumentor.instrument_app(app)
