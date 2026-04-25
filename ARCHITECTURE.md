# Architecture

## System Architecture

PHARMAFLOW AI is split into a Next.js frontend, a FastAPI backend, PostgreSQL, and local file/report storage.

```text
Browser
  -> Next.js frontend
  -> FastAPI /api/v1
  -> SQLAlchemy
  -> PostgreSQL
  -> LocalStorage abstraction
  -> pandas / ML services
  -> PDF report generator
```

## Request Flow

1. The browser authenticates through `/api/v1/auth/register` or `/api/v1/auth/login`.
2. The backend returns a JWT access token.
3. The frontend stores the JWT in local storage and sends it as a bearer token.
4. Upload requests post multipart files to `/api/v1/upload`.
5. The backend stores the file, calculates SHA-256 checksum, detects duplicate retries, records upload metadata, and schedules processing.
6. Processing loads CSV/XLSX, detects and applies schema mapping, cleans data, runs analytics, stores predictions, generates a PDF, and writes audit logs.
7. Dashboard, history, and report pages read persisted results from APIs.

## DB Design

### users

- `id`
- `email`
- `pharmacy_name`
- `hashed_password`
- `is_active`
- `created_at`

### uploads

- `id`
- `user_id`
- `original_filename`
- `storage_path`
- `content_type`
- `checksum`
- `status`
- `detected_schema`
- `column_mapping`
- `row_count`
- `error_message`
- `created_at`
- `processed_at`

### predictions

- `id`
- `upload_id`
- `user_id`
- `prediction_type`
- `payload`
- `created_at`

### reports

- `id`
- `upload_id`
- `user_id`
- `title`
- `storage_path`
- `payload`
- `generated_at`

### audit_logs

- `id`
- `user_id`
- `action`
- `resource_type`
- `resource_id`
- `metadata`
- `ip_address`
- `created_at`
