# PHARMAFLOW AI

PHARMAFLOW AI is a production-grade SaaS MVP for pharmacy analytics. Pharmacies can register, upload CSV/XLSX sales and inventory files, map flexible columns, run automated cleaning and analytics, review inventory forecasts, and keep upload/report history.

## Stack

- Frontend: Next.js 14 App Router, TypeScript, TailwindCSS, shadcn/ui-style components
- Backend: FastAPI, Python 3.11, SQLAlchemy
- Database: PostgreSQL
- Auth: JWT bearer authentication
- ML: pandas, scikit-learn, XGBoost, Prophet, Optuna
- Reports: PDF generation with ReportLab
- Deployment: Docker and docker-compose

## Project Structure

```text
pharmaflow-ai/
  frontend/
    app/
    components/
    hooks/
    lib/
    types/
  backend/
    app/
      api/
      core/
      db/
      ml/
      models/
      schemas/
      services/
      tasks/
    tests/
  docs/
```

## Local Setup

1. Create an environment file:

```bash
cp .env.example .env
```

2. Start the full platform:

```bash
docker compose up --build
```

3. Open the apps:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- OpenAPI JSON: http://localhost:8000/api/v1/openapi.json

## Backend Development

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+psycopg2://pharmaflow:pharmaflow@localhost:5432/pharmaflow
export SECRET_KEY=local-development-secret
uvicorn app.main:app --reload
```

Run tests:

```bash
cd backend
pytest
```

## Frontend Development

```bash
cd frontend
npm install
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1 npm run dev
```

## Input File Schema

Required business fields:

- `date`
- `medicine_name`
- `quantity_sold`
- `current_stock`
- `expiry_date`
- `supplier_name`
- `purchase_price`
- `selling_price`

The upload page supports explicit column mapping. The backend also detects common aliases such as `Drug Name`, `Qty Sold`, `Stock`, `Vendor`, `MRP`, and `Expiry`.

## Workflow

1. User registers or logs in.
2. User uploads CSV/XLSX file.
3. Backend stores file through the local storage abstraction.
4. Parser detects schema and applies mapping.
5. Cleaning removes duplicates, normalizes medicines, coerces dates/numerics, and fills safe defaults.
6. Analytics runs reorder, expiry, fast/slow movement, and 7/30-day forecasts.
7. Results are persisted in `predictions`.
8. PDF report is generated and stored.
9. Dashboard, reports, and history APIs expose saved results.
10. Reports can be downloaded through an authenticated PDF endpoint.

## Production Notes

- Replace `SECRET_KEY` with a long random secret.
- Use managed PostgreSQL with automated backups.
- Move `LocalStorage` behind S3-compatible storage when deploying multiple backend replicas.
- Replace FastAPI `BackgroundTasks` with Celery/RQ for high-throughput processing.
- Add Alembic migrations before schema changes in production.
