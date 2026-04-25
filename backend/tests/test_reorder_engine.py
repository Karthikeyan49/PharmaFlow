import pandas as pd

from app.ml.reorder import calculate_reorder_recommendations


def test_reorder_flags_low_stock_and_quantity():
    df = pd.DataFrame(
        {
            "date": pd.date_range("2026-04-01", periods=10, freq="D"),
            "medicine_name": ["Paracetamol"] * 10,
            "quantity_sold": [10] * 10,
            "current_stock": [50, 45, 40, 35, 30, 25, 20, 15, 12, 10],
            "expiry_date": pd.to_datetime(["2026-12-31"] * 10),
            "supplier_name": ["Acme"] * 10,
            "purchase_price": [1.0] * 10,
            "selling_price": [2.0] * 10,
        }
    )

    result = calculate_reorder_recommendations(
        df,
        low_stock_days_threshold=7,
        target_service_level_days=14,
    )[0]

    assert result["medicine_name"] == "Paracetamol"
    assert result["reorder_now"] is True
    assert result["suggested_reorder_quantity"] > 0
    assert result["movement"] == "fast_moving"
