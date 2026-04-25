## Completed

- Phase 1: repository structure, FastAPI application shell, JWT auth, upload API, storage abstraction, schema detection, audit logging, Docker base, and documentation.
- Phase 2: ML preprocessing, reorder engine, expiry engine, 7-day and 30-day forecast engine, dashboard API, report persistence, PDF export, and backend unit tests.
- Phase 3: Next.js frontend pages for login, dashboard, upload with flexible column mapping, history, and reports.

## In Progress

- No active implementation module. The MVP scaffold is ready for dependency-backed runtime validation.

## Next Immediate Task

- Run `docker compose up --build`, create a pharmacy account, upload a representative CSV/XLSX file, and verify the background processing lifecycle end to end.

## Pending

- Alembic migration scripts.
- Signed report download endpoint.
- Queue-backed workers for large uploads.
- S3 storage adapter.
- Organization/team roles and billing.
- CI pipeline with backend tests and frontend type checks.

## Risks

- Prophet and XGBoost increase Docker image size and build time.
- FastAPI background tasks run in-process and should be replaced before multi-replica production workloads.
- Forecast accuracy depends on upload history length and data quality.
- Local report paths are returned to the UI; production should expose authenticated download URLs instead.
