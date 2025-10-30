# Quick Start Guide

## TL;DR - Get Running in 2 Minutes

```bash
# 1. Start everything
docker compose up --build

# 2. In another terminal, run migrations
docker compose exec api alembic upgrade head

# 3. Seed test data
docker compose exec api python scripts/seed_data.py

# 4. Test the API
curl http://localhost:8080/v1/healthz
```

## Get a JWT Token

After seeding, the script prints a JWT. Or generate one:

```bash
docker compose exec api python scripts/generate_jwt.py 11111111-1111-1111-1111-111111111111 user
```

Use this token in the `Authorization: Bearer <token>` header for authenticated requests.

## Test Endpoints

### Health
```bash
curl http://localhost:8080/v1/healthz
```

### Ingest Events
```bash
curl -X POST http://localhost:8080/v1/events \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      {
        "user_id": "11111111-1111-1111-1111-111111111111",
        "source_id": "test",
        "event_id": "test-1",
        "type": "cough",
        "ts": "2025-01-20T12:00:00Z",
        "payload": {}
      }
    ]
  }'
```

### Get Plan
```bash
curl http://localhost:8080/v1/plan/today \
  -H "Authorization: Bearer YOUR_TOKEN"
```

