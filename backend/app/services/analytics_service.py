from datetime import datetime, timezone

import pandas as pd

from app.core.config import settings
from app.ml.expiry import calculate_expiry_risk
from app.ml.forecast import forecast_medicine_demand
from app.ml.reorder import calculate_reorder_recommendations


def run_analytics(df: pd.DataFrame) -> dict:
    reorder = calculate_reorder_recommendations(
        df,
        low_stock_days_threshold=settings.LOW_STOCK_DAYS_THRESHOLD,
        target_service_level_days=settings.TARGET_SERVICE_LEVEL_DAYS,
    )
    expiry = calculate_expiry_risk(df, risk_days=settings.EXPIRY_RISK_DAYS)
    forecast = forecast_medicine_demand(df)

    top_medicines = (
        df.groupby("medicine_name")["quantity_sold"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
        .rename(columns={"quantity_sold": "total_quantity_sold"})
        .to_dict(orient="records")
    )

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "low_stock_count": sum(1 for item in reorder if item["reorder_now"]),
            "expiring_count": len(expiry),
            "medicine_count": int(df["medicine_name"].nunique()),
            "row_count": int(len(df)),
        },
        "reorder_recommendations": reorder,
        "expiry_risks": expiry,
        "demand_forecast": forecast,
        "top_medicines": top_medicines,
    }


def dashboard_from_payload(upload_id: str, payload: dict) -> dict:
    summary = payload.get("summary", {})
    forecast = payload.get("demand_forecast", [])
    top = payload.get("top_medicines", [])

    chart = [
        {
            "medicine_name": item["medicine_name"],
            "horizon_days": item["horizon_days"],
            "predicted_quantity": item["predicted_quantity"],
        }
        for item in forecast
        if item.get("horizon_days") in {7, 30}
    ][:30]

    return {
        "low_stock_count": summary.get("low_stock_count", 0),
        "expiring_count": summary.get("expiring_count", 0),
        "top_medicines": top,
        "forecast_chart": chart,
        "latest_upload_id": upload_id,
        "generated_at": payload.get("generated_at"),
    }
