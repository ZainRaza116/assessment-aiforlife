# Respiratory Wellbeing Backend

Production-grade, privacy-aware backend slice for a respiratory wellbeing app. Ingests user health & context events, computes same-day coaching recommendations, and exposes a secure API.

## Features

- **POST /v1/events**: Batch ingest up to 500 events, idempotent deduplication
- **GET /v1/plan/today**: Generate personalized daily breathing plan from last 24h events
- **JWT Authentication**: OAuth2 Bearer tokens with role-based access (user/admin)
- **Rate Limiting**: Simple in-memory rate limiter
- **Observability**: Structured logging, request IDs, OpenTelemetry traces, Prometheus metrics
- **PostgreSQL**: Normalized schema with migrations via Alembic
- **Docker**: Multi-stage Dockerfile + docker-compose for local dev

## Quickstart

### Option 1: Docker Compose (Recommended)

```bash
docker compose up --build
```

This starts:
- PostgreSQL on port 5432
- API on http://localhost:8080

### Option 2: Local Development

1. **Create virtualenv and install dependencies**

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/Mac:
source .venv/bin/activate

pip install -U pip
pip install -e .
```

2. **Set up environment**

Create `.env` file (see `.env.example` for template):

```env
APP_ENV=dev
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/respiratory
```

3. **Start PostgreSQL** (or use docker-compose)

```bash
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=respiratory postgres:15
```

4. **Run migrations**

```bash
alembic upgrade head
```

5. **Seed test data (optional)**

```bash
python scripts/seed_data.py
```

This creates a test user and sample events, and prints a JWT token.

6. **Start API**

```bash
uvicorn src.main:app --reload --port 8000
```

## API Usage

### Generate JWT Token

```bash
python scripts/generate_jwt.py <user-id> [role]
# Example:
python scripts/generate_jwt.py 11111111-1111-1111-1111-111111111111 user
```

### Health Checks

```bash
# Health
curl http://localhost:8000/v1/healthz

# Readiness
curl http://localhost:8000/v1/readyz

# Metrics
curl http://localhost:8000/metrics
```

### Ingest Events

```bash
curl -X POST http://localhost:8000/v1/events \
  -H "Authorization: Bearer <YOUR_JWT>" \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      {
        "user_id": "11111111-1111-1111-1111-111111111111",
        "source_id": "ios-watch",
        "event_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        "type": "cough",
        "ts": "2025-01-20T12:00:00Z",
        "payload": {"intensity": 2}
      }
    ]
  }'
```

### Get Today's Plan

```bash
curl http://localhost:8000/v1/plan/today \
  -H "Authorization: Bearer <YOUR_JWT>"
```

## Testing

The project uses pytest for both unit and integration testing, with separate test suites focusing on different aspects of the system:

### Unit Tests
```bash
pytest tests/unit
```

Unit tests cover core business logic including:
- Plan generation rules (cough frequency → rescue inhaler)
- Sleep quality assessment
- Environmental factor analysis
- Plan confidence scoring
- Multiple trigger combinations

### Integration Tests
```bash
pytest tests/integration
```

Integration tests verify API behavior:
- Event ingestion idempotency
- JWT authentication
- Rate limiting
- Request validation
- Error handling

### Test Database
Tests use SQLite in-memory databases for speed and isolation:
- Unit tests: Fresh DB per test
- Integration tests: Shared DB with connection pooling
- Migrations tested against PostgreSQL

### Running Tests
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/unit/test_plan_engine.py

# Run with coverage
pytest --cov=src

# Parallel execution
pytest -n auto
```

## Database Schema

```mermaid
erDiagram
    User {
        string(36) id PK "UUID"
        string(16) role "default: user"
        timestamp created_at
        timestamp updated_at
    }

    Event {
        int id PK "autoincrement"
        string(36) user_id FK "UUID"
        string(64) source_id
        string(36) event_id "UUID"
        string(16) type
        timestamp ts
        json payload
        timestamp created_at
        timestamp updated_at
    }

    Plan {
        int id PK "autoincrement"
        string(36) user_id FK "UUID"
        date date
        json actions "list"
        json rationale "list"
        string(8) confidence "low|medium|high"
        timestamp created_at
        timestamp updated_at
    }

    User ||--o{ Event : "has many"
    User ||--o{ Plan : "has many"
    
ERD screenshot (auto-generated):

![ERD](docs/erd.png)
```

Key points about the schema:
- All tables inherit `created_at` and `updated_at` timestamp fields
- Events table has a unique constraint on (user_id, source_id, event_id) for idempotency
- Plans table has a unique constraint on (user_id, date) as there's one plan per user per day
- User IDs are UUIDs, stored as strings to maintain compatibility across systems
- JSON columns store flexible payloads while maintaining a stable schema
- Indexes are created on frequently queried fields (user_id, ts, date)
- Minimal PII is stored in line with privacy requirements

## Project Structure

```
respiratory-backend/
├── src/
│   ├── api/v1/          # API endpoints, schemas, dependencies
│   ├── core/            # Config, database, security
│   ├── models/          # SQLAlchemy models
│   ├── services/        # Business logic (plan engine, ingestion)
│   └── main.py         # FastAPI app entry
├── migrations/          # Alembic migrations
├── tests/               # Unit and integration tests
├── docs/                # Architecture, API, privacy docs
├── infrastructure/      # Terraform IaC stubs
└── scripts/            # Utility scripts

```

## Documentation

- [ARCHITECTURE.md](docs/ARCHITECTURE.md) - System design, scaling strategy
- [API.md](docs/API.md) - API examples and usage
- [PRIVACY.md](docs/PRIVACY.md) - Privacy & threat model
- [DEPLOYMENT.md](docs/DEPLOYMENT.md) - Deployment guide

## Development

```bash
# Format code
make format
# or
black src tests
isort src tests

# Lint
make lint
# or
ruff check src tests

# Run with hot reload
make dev
```

## License

Assessment project.

## Submission checklist

Before submitting, ensure the following artifacts are present in the repository (all are included):

- [x] Runnable code with FastAPI endpoints: `POST /v1/events`, `GET /v1/plan/today`
- [x] Authentication: JWT-based (HS256) with role claims (user/admin). See `src/core/security.py` and `src/api/v1/dependencies/auth.py`.
- [x] Idempotent ingestion: uniqueness enforced on (user_id, source_id, event_id) with `ON CONFLICT DO NOTHING` in `src/services/event_ingestion.py` and migration `migrations/versions/0001_initial.py`.
- [x] Rule-based plan engine with unit tests: `src/services/plan_engine.py` and `tests/unit/test_plan_engine.py`.
- [x] Integration test for ingestion: `tests/integration/test_ingest.py`.
- [x] Alembic migrations: `migrations/` (initial migration present).
- [x] Dockerfile & Makefile for local development and packaging.
- [x] GitHub Actions workflows to run tests: `.github/workflows/ci.yml` and `.github/workflows/test.yml`.
- [x] ERD screenshot: `docs/erd.png` (linked above) and Mermaid diagram in this README.
- [x] Postman collection: `docs/postman_collection.json` (minimal collection with auth + two endpoints).
- [x] Data retention purge script: `scripts/purge_old_events.py` and configurable `DATA_RETENTION_DAYS` in `.env.example` and `src/core/config.py`.
- [x] Observability: structured logging with request IDs, OpenTelemetry instrumentation stub, and Prometheus metrics endpoint `/metrics`.
- [x] Rate limiting middleware: `src/api/middleware/rate_limit.py` (simple in-memory limiter; recommend Redis in prod).
- [x] Privacy & Threat Model: `docs/PRIVACY.md` and masking of tokens/user IDs in structured logs (`src/api/middleware/logging.py`).

Caveats & notes:

- The `env_service` currently returns simulated environment readings; replace `_simulated_fetch_env` in `src/services/env_service.py` with a real HTTP call (use `httpx` with timeouts and retries) for production.
- For production-grade retry/circuit-breaker behavior consider `tenacity` or `pybreaker`; a simple retry decorator is included at `src/utils/retry.py`.
- `scripts/seed_data.py` prints a test JWT for local development — remove or protect this in production.
- Some development dependencies (structlog, opentelemetry packages) need to be installed in your environment; CI installs dependencies in workflows.

If you want, I can also:

- Run the test suite locally and fix any lint/type issues that appear in this environment.
- Replace the simulated env fetch with an `httpx` implementation and add an integration test with HTTPX mocking.
- Add a short RELEASE.md or submission README summarizing commands to run the service and tests.
