from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.upload import UploadResponse
from app.services.auth_service import get_current_user
from app.services.upload_service import create_upload
from app.tasks.upload_tasks import process_upload_task

router = APIRouter()


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_file(
    request: Request,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    column_mapping: str | None = Form(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UploadResponse:
    upload, retry_safe = await create_upload(
        db,
        user_id=current_user.id,
        file=file,
        column_mapping_json=column_mapping,
        ip_address=request.client.host if request.client else None,
    )
    if not retry_safe and upload.status == "pending":
        background_tasks.add_task(process_upload_task, upload.id)
    return UploadResponse(
        upload=upload,
        message="Upload accepted for processing." if not retry_safe else "Duplicate upload detected; returning existing result.",
        retry_safe=retry_safe,
    )
