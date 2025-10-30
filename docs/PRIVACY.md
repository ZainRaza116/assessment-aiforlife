# Privacy & Threat Model

## Privacy
- Treat all user data as PHI-adjacent. Avoid free text; structured payloads only.
- Store timestamps in UTC. Accept locale offset in payload but normalize to UTC.
- Minimal PII in DB (no names/emails). Use user UUIDs.
- Mask tokens/ids in logs; never log full JWT or payloads containing PHI.
- Data retention configurable; future scheduled purge job to delete aged events.

## Threat Model
- Authentication: OAuth2 Bearer JWT (HS256). Rotate secret via Secrets Manager in prod.
- Authorization: role claim (user/admin). User can only access own resources.
- Input validation: Pydantic v2 models enforce schema and types.
- Replay protection: Idempotency enforced via unique composite index.
- Rate limiting: Per-user/IP to mitigate brute force and abuse.
- Secure defaults: CORS restricted in prod; HTTPS via ALB/APIGW; least-privilege IAM.
- Backups & HA: Multi-AZ RDS, automated backups, encryption at rest and in transit.
