from datetime import datetime, timezone

import pandas as pd


def calculate_expiry_risk(df: pd.DataFrame, *, risk_days: int = 30) -> list[dict]:
    today = pd.Timestamp(datetime.now(timezone.utc).date())
    latest = df.sort_values("date").groupby("medicine_name", as_index=False).tail(1)
    risks: list[dict] = []

    for _, row in latest.iterrows():
        expiry_date = pd.Timestamp(row["expiry_date"]).tz_localize(None)
        days_to_expiry = int((expiry_date - today).days)
        if days_to_expiry > risk_days:
            continue

        medicine_rows = df[df["medicine_name"] == row["medicine_name"]]
        avg_daily_sales = (
            medicine_rows.groupby(pd.Grouper(key="date", freq="D"))["quantity_sold"].sum().mean()
        )
        projected_sales_before_expiry = max(0, days_to_expiry) * float(avg_daily_sales or 0)
        unsold_units_at_risk = max(0, float(row["current_stock"]) - projected_sales_before_expiry)

        risks.append(
            {
                "medicine_name": row["medicine_name"],
                "expiry_date": expiry_date.date().isoformat(),
                "days_to_expiry": days_to_expiry,
                "current_stock": round(float(row["current_stock"]), 2),
                "unsold_units_at_risk": round(unsold_units_at_risk, 2),
                "risk_level": "expired" if days_to_expiry < 0 else "high" if unsold_units_at_risk > 0 else "watch",
            }
        )

    return sorted(risks, key=lambda item: item["days_to_expiry"])
