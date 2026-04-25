from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.prediction import Prediction
from app.models.user import User
from app.schemas.dashboard import DashboardResponse
from app.services.analytics_service import dashboard_from_payload
from app.services.auth_service import get_current_user

router = APIRouter()


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    prediction = db.scalar(
        select(Prediction)
        .where(Prediction.user_id == current_user.id, Prediction.prediction_type == "pharmacy_analytics")
        .order_by(desc(Prediction.created_at))
    )
    if not prediction:
        return {
            "low_stock_count": 0,
            "expiring_count": 0,
            "top_medicines": [],
            "forecast_chart": [],
            "latest_upload_id": None,
            "generated_at": None,
        }
    return dashboard_from_payload(prediction.upload_id, prediction.payload)
