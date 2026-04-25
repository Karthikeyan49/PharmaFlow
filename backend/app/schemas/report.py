from datetime import datetime

from pydantic import BaseModel


class ReportRead(BaseModel):
    id: str
    upload_id: str
    title: str
    storage_path: str
    payload: dict
    generated_at: datetime

    model_config = {"from_attributes": True}
