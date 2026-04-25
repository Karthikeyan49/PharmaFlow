import pandas as pd

from app.ml.preprocess import detect_schema, parse_and_clean


def test_parser_detects_and_cleans_flexible_columns(tmp_path):
    source = pd.DataFrame(
        [
            {
                "Sale Date": "2026-04-01",
                "Drug Name": "  amoxicillin 500mg ",
                "Qty Sold": "5",
                "Stock": "20",
                "Expiry": "2026-05-01",
                "Vendor": None,
                "Cost": "2.5",
                "MRP": "4.0",
            },
            {
                "Sale Date": "2026-04-01",
                "Drug Name": "  amoxicillin 500mg ",
                "Qty Sold": "5",
                "Stock": "20",
                "Expiry": "2026-05-01",
                "Vendor": None,
                "Cost": "2.5",
                "MRP": "4.0",
            },
        ]
    )
    path = tmp_path / "sales.csv"
    source.to_csv(path, index=False)

    raw = pd.read_csv(path)
    detected = detect_schema(raw)
    cleaned, _ = parse_and_clean(path)

    assert detected["medicine_name"] == "Drug Name"
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["medicine_name"] == "Amoxicillin 500Mg"
    assert cleaned.iloc[0]["supplier_name"] == "Unknown"


def test_parser_supports_explicit_column_mapping(tmp_path):
    source = pd.DataFrame(
        [
            {
                "when": "2026-04-01",
                "item_name": "Cetirizine",
                "sold": 3,
                "left": 12,
                "expires": "2026-06-01",
            }
        ]
    )
    path = tmp_path / "mapped.csv"
    source.to_csv(path, index=False)

    cleaned, _ = parse_and_clean(
        path,
        {
            "date": "when",
            "medicine_name": "item_name",
            "quantity_sold": "sold",
            "current_stock": "left",
            "expiry_date": "expires",
        },
    )

    assert cleaned.iloc[0]["medicine_name"] == "Cetirizine"
    assert cleaned.iloc[0]["current_stock"] == 12
