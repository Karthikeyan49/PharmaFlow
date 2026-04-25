from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from starlette import status
from fastapi import HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.report import Report
from app.models.user import User
from app.schemas.report import ReportRead
from app.services.auth_service import get_current_user

router = APIRouter()


@router.get("/reports", response_model=list[ReportRead])
def get_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Report]:
    return list(
        db.scalars(
            select(Report)
            .where(Report.user_id == current_user.id)
            .order_by(desc(Report.generated_at))
            .limit(50)
        )
    )


@router.get("/reports/{report_id}/download")
def download_report(
    report_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FileResponse:
    report = db.scalar(
        select(Report).where(Report.id == report_id, Report.user_id == current_user.id)
    )
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    path = Path(report.storage_path)
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report file is unavailable.")

    return FileResponse(path, media_type="application/pdf", filename=f"{report.title}.pdf")
