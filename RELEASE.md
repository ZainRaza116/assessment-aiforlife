# Release Summary

## One-line submission description
This repo contains a FastAPI service implementing idempotent batch ingestion and a deterministic rule-based Daily Breathing Plan. It includes Alembic migrations, unit and integration tests, Dockerfile and CI workflows, ERD and architecture notes, privacy/threat discussion, and a Terraform IaC stub.

## Quick verification steps

1. Start dev environment
```powershell
# Create venv and install
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -U pip
pip install -e .

# Start PostgreSQL (if not using docker-compose)
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=respiratory postgres:15
```

2. Migrate and seed
```powershell
# Run migrations
alembic upgrade head

# Seed test data (creates user, events, prints JWT)
python scripts/seed_data.py
```

3. Run tests
```powershell
# Run unit tests
pytest -q tests/unit

# Run integration tests
pytest -q tests/integration

# Or run all tests
pytest -q
```

4. Try endpoints (use JWT from seed_data.py)
```powershell
# Using HTTPie (replace <JWT> with token from seed script)
http POST :8000/v1/events Authorization:"Bearer <JWT>" events:='[{"user_id":"11111111-1111-1111-1111-111111111111","source_id":"ios-watch","event_id":"aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa","type":"cough","ts":"2025-10-30T12:00:00Z","payload":{}}]'
http :8000/v1/plan/today Authorization:"Bearer <JWT>"
```

## Caveats and notes

- Environment provider (src/services/env_service.py) uses a placeholder URL. Replace with your provider or inject provider_url.
- Rate limiter is in-memory for demo purposes. Use Redis/central store in production.
- Scripts/seed_data.py prints a JWT for local dev convenience — remove for production.
- Terraform stub describes architecture but does not provision resources. See docs/DEPLOYMENT.md for AWS setup.