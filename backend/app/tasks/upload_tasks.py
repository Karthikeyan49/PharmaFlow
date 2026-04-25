from app.db.session import SessionLocal
from app.services.upload_service import process_upload


def process_upload_task(upload_id: str) -> None:
    db = SessionLocal()
    try:
        process_upload(db, upload_id)
    finally:
        db.close()
