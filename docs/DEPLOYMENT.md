# Deployment

## Local
- Start Postgres (docker-compose recommended)
- Set `DATABASE_URL`
- Run `alembic upgrade head`
- Start API: `uvicorn src.main:app --host 0.0.0.0 --port 8000`

## Docker
- Build: `docker build -t respiratory-backend:latest .`
- Run: `docker run -p 8080:8080 --env-file .env respiratory-backend:latest`

## AWS Path (stub)
- API Gateway -> ECS Fargate service running this container
- RDS PostgreSQL (Aurora Serverless v2 optional)
- ElastiCache Redis for rate limiting & caching
- SQS between API and ingestion worker (optional async path)

### Data retention / purge scheduling

Purge old events using the provided script `scripts/purge_old_events.py` and the `DATA_RETENTION_DAYS` setting.

Suggested scheduling options for production:

- CloudWatch Events / EventBridge rule (cron or rate) to trigger a Lambda that runs the purge, or to invoke a Fargate task on a schedule.
- EC2/ECS crontab or a small scheduled Fargate task that runs `python scripts/purge_old_events.py` with appropriate IAM permissions to access the database.

Example EventBridge cron expression for daily run at 03:00 UTC:

```
cron(0 3 * * ? *)
```

Ensure the purge runs with an IAM role that has access to the RDS database (or run it inside the VPC), and monitor the purge job via CloudWatch logs and alarms for failures.

## Switch to Async Ingestion
Switch when:
- Ingestion latency impacts p95 API times
- Backpressure needed for bursts (>1k rps)

Approach:
- API writes small messages to SQS/Kinesis with idempotency key
- Worker service batches to Postgres with COPY/UPSERT
- DLQ for poison messages; metrics on lag and throughput
