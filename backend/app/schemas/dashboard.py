from pydantic import BaseModel


class DashboardResponse(BaseModel):
    low_stock_count: int
    expiring_count: int
    top_medicines: list[dict]
    forecast_chart: list[dict]
    latest_upload_id: str | None = None
    generated_at: str | None = None
