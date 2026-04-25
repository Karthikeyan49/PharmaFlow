from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import structlog
from fastapi import UploadFile
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.exceptions import UploadValidationError
from app.ml.preprocess import detect_schema, load_pharmacy_file, parse_and_clean
from app.models.prediction import Prediction
from app.models.upload import Upload
from app.services.analytics_service import run_analytics
from app.services.audit_service import write_audit_log
from app.services.report_service import generate_pdf_report
from app.services.storage import LocalStorage

logger = structlog.get_logger(__name__)


def parse_column_mapping(column_mapping_json: str | None) -> dict | None:
    if not column_mapping_json:
        return None
    try:
        mapping = json.loads(column_mapping_json)
    except json.JSONDecodeError as exc:
        raise UploadValidationError("Column mapping must be valid JSON.", code="invalid_column_mapping") from exc
    if not isinstance(mapping, dict):
        raise UploadValidationError("Column mapping must be a JSON object.", code="invalid_column_mapping")
    return mapping


def _json_safe(value: Any) -> Any:
    if hasattr(value, "item"):
        return value.item()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_safe(item) for item in value]
    return value


async def create_upload(
    db: Session,
    *,
    user_id: str,
    file: UploadFile,
    column_mapping_json: str | None = None,
    ip_address: str | None = None,
) -> tuple[Upload, bool]:
    mapping = parse_column_mapping(column_mapping_json)
    storage = LocalStorage()
    storage_path, checksum, _ = await storage.save_upload(user_id, file)

    existing = db.scalar(
        select(Upload)
        .where(Upload.user_id == user_id, Upload.checksum == checksum)
        .order_by(desc(Upload.created_at))
    )
    if existing:
        Path(storage_path).unlink(missing_ok=True)
        write_audit_log(
            db,
            user_id=user_id,
            action="upload.retry_detected",
            resource_type="upload",
            resource_id=existing.id,
            metadata={"checksum": checksum},
            ip_address=ip_address,
        )
        return existing, True

    raw_df = load_pharmacy_file(storage_path)
    detected_schema = detect_schema(raw_df)
    upload = Upload(
        user_id=user_id,
        original_filename=file.filename or "upload",
        storage_path=storage_path,
        content_type=file.content_type,
        checksum=checksum,
        status="pending",
        detected_schema=detected_schema,
        column_mapping=mapping,
        row_count=int(len(raw_df)),
    )
    db.add(upload)
    db.commit()
    db.refresh(upload)

    write_audit_log(
        db,
        user_id=user_id,
        action="upload.created",
        resource_type="upload",
        resource_id=upload.id,
        metadata={"filename": upload.original_filename, "rows": upload.row_count},
        ip_address=ip_address,
    )
    return upload, False


def process_upload(db: Session, upload_id: str) -> None:
    upload = db.get(Upload, upload_id)
    if not upload:
        logger.warning("upload_missing", upload_id=upload_id)
        return

    try:
        upload.status = "processing"
        db.commit()

        cleaned_df, detected = parse_and_clean(upload.storage_path, upload.column_mapping)
        payload = _json_safe(run_analytics(cleaned_df))

        db.add(
            Prediction(
                upload_id=upload.id,
                user_id=upload.user_id,
                prediction_type="pharmacy_analytics",
                payload=payload,
            )
        )
        upload.detected_schema = detected
        upload.row_count = int(len(cleaned_df))
        upload.status = "completed"
        upload.processed_at = datetime.now(timezone.utc)
        upload.error_message = None
        db.commit()

        generate_pdf_report(db, user_id=upload.user_id, upload_id=upload.id, payload=payload)
        write_audit_log(
            db,
            user_id=upload.user_id,
            action="upload.processed",
            resource_type="upload",
            resource_id=upload.id,
            metadata={"summary": payload.get("summary", {})},
        )
    except Exception as exc:
        logger.exception("upload_processing_failed", upload_id=upload.id, error=str(exc))
        db.rollback()
        upload = db.get(Upload, upload_id)
        if upload:
            upload.status = "failed"
            upload.error_message = str(exc)
            upload.processed_at = datetime.now(timezone.utc)
            db.commit()
