# API Spec

Base path: `/api/v1`

Authentication: JWT bearer token in `Authorization: Bearer <token>` for all endpoints except register and login.

## POST /auth/register

Creates a pharmacy user and returns an access token.

Request:

```json
{
  "email": "owner@example.com",
  "password": "strong-password",
  "pharmacy_name": "City Care Pharmacy"
}
```

Response:

```json
{
  "access_token": "jwt",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "owner@example.com",
    "pharmacy_name": "City Care Pharmacy"
  }
}
```

## POST /auth/login

Authenticates an existing user.

Request:

```json
{
  "email": "owner@example.com",
  "password": "strong-password"
}
```

Response: same as register.

## POST /upload

Uploads CSV/XLSX and starts processing.

Content type: `multipart/form-data`

Fields:

- `file`: CSV/XLSX file
- `column_mapping`: optional JSON object mapping canonical fields to source columns

Example mapping:

```json
{
  "date": "Sale Date",
  "medicine_name": "Drug Name",
  "quantity_sold": "Qty Sold",
  "current_stock": "Stock",
  "expiry_date": "Expiry"
}
```

Response:

```json
{
  "upload": {
    "id": "uuid",
    "original_filename": "sales.csv",
    "status": "pending",
    "checksum": "sha256",
    "row_count": 1200,
    "detected_schema": {},
    "column_mapping": {},
    "error_message": null,
    "created_at": "2026-04-25T10:00:00Z",
    "processed_at": null
  },
  "message": "Upload accepted for processing.",
  "retry_safe": false
}
```

## GET /dashboard

Returns latest completed analytics.

Response:

```json
{
  "low_stock_count": 4,
  "expiring_count": 2,
  "top_medicines": [],
  "forecast_chart": [],
  "latest_upload_id": "uuid",
  "generated_at": "2026-04-25T10:05:00Z"
}
```

## GET /reports

Returns generated report records for the authenticated user.

Response:

```json
[
  {
    "id": "uuid",
    "upload_id": "uuid",
    "title": "Pharmacy Analytics Report",
    "storage_path": "/app/storage/reports/user/report.pdf",
    "payload": {},
    "generated_at": "2026-04-25T10:05:00Z"
  }
]
```

## GET /reports/{report_id}/download

Downloads a generated PDF report for the authenticated user.

Response:

- `200 application/pdf`
- `404` when the report or file is not available

## GET /history

Returns the latest 50 uploads for the authenticated user.

Response:

```json
[
  {
    "id": "uuid",
    "original_filename": "sales.csv",
    "status": "completed",
    "checksum": "sha256",
    "row_count": 1200,
    "detected_schema": {},
    "column_mapping": {},
    "error_message": null,
    "created_at": "2026-04-25T10:00:00Z",
    "processed_at": "2026-04-25T10:05:00Z"
  }
]
```
