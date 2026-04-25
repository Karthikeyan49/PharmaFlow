# Roadmap

## Phase 1

- Establish monorepo structure.
- Implement FastAPI app, API versioning, config, database session, and exception handlers.
- Create `users`, `uploads`, `predictions`, `reports`, and `audit_logs` models.
- Implement JWT signup/login.
- Implement CSV/XLSX upload with retry-safe checksum detection.
- Add schema detection, flexible mapping, upload history, and audit logs.
- Create baseline documentation.

## Phase 2

- Build preprocessing pipeline for duplicate removal, missing value handling, numeric/date coercion, and medicine normalization.
- Build reorder engine using `current_stock / avg_daily_sales`.
- Build expiry risk engine for 30-day expiry and unsold risk.
- Build forecast engine for 7-day and 30-day demand forecasting with Prophet/XGBoost fallbacks.
- Persist analytics payloads and generate PDF reports.
- Add dashboard, reports, and history APIs.
- Add unit tests for parser, reorder, and forecast engines.

## Phase 3

- Build Next.js 14 frontend with TypeScript and TailwindCSS.
- Implement login/register.
- Implement dashboard widgets, forecast chart, top medicines, upload UI, history, and reports.
- Add Dockerized frontend deployment.
- Polish production onboarding, CI/CD, role-based access, and S3 storage.
