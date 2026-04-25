import pandas as pd

from app.ml.forecast import forecast_medicine_demand


def test_forecast_returns_7_and_30_day_horizons():
    df = pd.DataFrame(
        {
            "date": pd.date_range("2026-03-01", periods=20, freq="D"),
            "medicine_name": ["Azithromycin"] * 20,
            "quantity_sold": [2, 3, 4, 3, 5] * 4,
            "current_stock": [100] * 20,
            "expiry_date": pd.to_datetime(["2026-12-31"] * 20),
            "supplier_name": ["Acme"] * 20,
            "purchase_price": [1.0] * 20,
            "selling_price": [2.0] * 20,
        }
    )

    result = forecast_medicine_demand(df)
    horizons = {item["horizon_days"] for item in result}

    assert horizons == {7, 30}
    assert all(item["predicted_quantity"] >= 0 for item in result)
