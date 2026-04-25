from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.upload import Upload
from app.models.user import User
from app.schemas.upload import UploadRead
from app.services.auth_service import get_current_user

router = APIRouter()


@router.get("/history", response_model=list[UploadRead])
def get_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Upload]:
    return list(
        db.scalars(
            select(Upload)
            .where(Upload.user_id == current_user.id)
            .order_by(desc(Upload.created_at))
            .limit(50)
        )
    )
