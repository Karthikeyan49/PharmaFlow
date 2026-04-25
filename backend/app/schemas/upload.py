from datetime import datetime

from pydantic import BaseModel


class UploadRead(BaseModel):
    id: str
    original_filename: str
    status: str
    checksum: str
    row_count: int
    detected_schema: dict | None = None
    column_mapping: dict | None = None
    error_message: str | None = None
    created_at: datetime
    processed_at: datetime | None = None

    model_config = {"from_attributes": True}


class UploadResponse(BaseModel):
    upload: UploadRead
    message: str
    retry_safe: bool = False
