# Deployment

## Docker Setup

Start the full stack:

```bash
cp .env.example .env
docker compose up --build
```

Services:

- `postgres`: PostgreSQL 16
- `backend`: FastAPI API on port 8000
- `frontend`: Next.js app on port 3000

## Environment Variables

Backend:

- `DATABASE_URL`
- `SECRET_KEY`
- `STORAGE_ROOT`
- `REPORTS_ROOT`
- `CORS_ORIGINS`
- `MAX_UPLOAD_MB`
- `LOW_STOCK_DAYS_THRESHOLD`
- `EXPIRY_RISK_DAYS`
- `TARGET_SERVICE_LEVEL_DAYS`

Frontend:

- `NEXT_PUBLIC_API_BASE_URL`

PostgreSQL:

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`

## Production Deployment Steps

1. Build backend and frontend images in CI.
2. Push images to a private registry.
3. Provision PostgreSQL with backups, monitoring, and restricted network access.
4. Set a long random `SECRET_KEY`.
5. Configure HTTPS, trusted domains, and strict CORS origins.
6. Mount durable storage or replace `LocalStorage` with S3-compatible storage.
7. Run Alembic migrations before releasing new backend images.
8. Deploy backend workers separately once FastAPI background tasks are replaced by a queue.
9. Configure application logs to a centralized log platform.
10. Add uptime checks for `/health`.

## Scaling Notes

- Do not use local file storage across multiple backend replicas without shared storage.
- Move analytics processing to Celery/RQ for large files and retries.
- Store PDF artifacts in S3 and expose signed URLs from an authenticated endpoint.
- Cache dashboard payloads when upload volume grows.
