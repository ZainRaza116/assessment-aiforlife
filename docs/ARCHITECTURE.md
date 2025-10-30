# Architecture

## Components
- FastAPI service (Python 3.12)
- PostgreSQL for durable storage (users, events, plans)
- Alembic for migrations
- Simple in-memory rate limiting (Redis recommended in prod)
- OpenTelemetry stubs (OTLP optional)

## API
- POST /v1/events: batch ingest up to 500, idempotent on (user_id, source_id, event_id)
- GET /v1/plan/today: compute rule-based plan from last 24h events
- Auth: OAuth2 Bearer JWT (HS256) with role: user|admin

## Data Model
- `event(user_id, source_id, event_id, ts, type, payload)` unique index on (user_id, source_id, event_id)
- `plan(user_id, date, actions, rationale, confidence)` unique index on (user_id, date)
- `user(id, role)` minimal PII

## Idempotency & Consistency
- PostgreSQL `ON CONFLICT DO NOTHING` for ingestion
- Unique composite index enforces dedupe
- Plans are deterministic from last 24h; upsert-on-read or cache in future

## Observability
- Structured logs (structlog suggested), request IDs middleware (todo)
- Traces/metrics via OpenTelemetry exporters (console/OTLP)

## Security & Privacy
- JWT auth, role check
- Minimal PHI storage; mask PII in logs; all timestamps UTC
- Data retention via scheduled job (future work)

## Scaling to 50M events/day, 500 rps
- Partition `event` by time (daily) or hash(user_id) using native partitioning
- Batch writes via COPY or buffered inserts; use SQS/Kinesis for async ingestion
- Use Redis for idempotency keys TTL for at-least-once sources
- Read replicas for analytics; CQRS if needed
- Horizontal scale API (ECS Fargate), multi-AZ RDS, provisioned IOPS
- DLQ for poison messages; backpressure via autoscaling & queue depth

## AWS IaC (stub)
- API Gateway -> ECS Fargate service (or Lambda)
- RDS PostgreSQL (Aurora Serverless v2 for scale-to-zero dev)
- SQS for async ingestion pipeline (future)
- CloudWatch logs/alarms; OTLP collector optional
