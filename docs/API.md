# API Examples

## Auth

Generate a JWT (dev only):

```python
from src.core.security import create_access_token
print(create_access_token("<user-uuid>", "user"))
```

## Health

```
http :8000/v1/healthz
http :8000/v1/readyz
```

## Ingest Events

```
http POST :8000/v1/events \
  Authorization:"Bearer <JWT>" \
  events:='[
    {
      "user_id": "11111111-1111-1111-1111-111111111111",
      "source_id": "ios-watch",
      "event_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
      "type": "cough",
      "ts": "2025-10-30T12:00:00Z",
      "payload": {"intensity": 2}
    }
  ]'
```

## Get Today Plan

```
http :8000/v1/plan/today Authorization:"Bearer <JWT>"
```
