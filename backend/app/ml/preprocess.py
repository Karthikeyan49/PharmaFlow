from pathlib import Path
import re

import pandas as pd

from app.core.exceptions import UploadValidationError

EXPECTED_COLUMNS = [
    "date",
    "medicine_name",
    "quantity_sold",
    "current_stock",
    "expiry_date",
    "supplier_name",
    "purchase_price",
    "selling_price",
]

REQUIRED_COLUMNS = {"date", "medicine_name", "quantity_sold", "current_stock", "expiry_date"}

ALIASES = {
    "date": {"date", "sale_date", "sales_date", "transaction_date", "sold_on"},
    "medicine_name": {"medicine_name", "medicine", "drug", "drug_name", "product", "product_name", "item"},
    "quantity_sold": {"quantity_sold", "qty_sold", "sold_qty", "sales_qty", "quantity", "units_sold"},
    "current_stock": {"current_stock", "stock", "stock_on_hand", "inventory", "available_stock"},
    "expiry_date": {"expiry_date", "expiration_date", "expires_on", "exp_date", "expiry"},
    "supplier_name": {"supplier_name", "supplier", "vendor", "distributor"},
    "purchase_price": {"purchase_price", "cost_price", "cost", "buy_price"},
    "selling_price": {"selling_price", "sale_price", "price", "mrp", "retail_price"},
}


def normalize_column_name(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower())
    return cleaned.strip("_")


def normalize_medicine_name(value: object) -> str:
    text = "" if pd.isna(value) else str(value)
    return re.sub(r"\s+", " ", text.strip()).title()


def load_pharmacy_file(path: str | Path) -> pd.DataFrame:
    file_path = Path(path)
    if file_path.suffix.lower() == ".csv":
        return pd.read_csv(file_path)
    if file_path.suffix.lower() == ".xlsx":
        return pd.read_excel(file_path)
    raise UploadValidationError("Unsupported file extension.", code="unsupported_file_type")


def detect_schema(df: pd.DataFrame) -> dict[str, str | None]:
    normalized_to_original = {normalize_column_name(column): column for column in df.columns}
    detected: dict[str, str | None] = {}

    for canonical, aliases in ALIASES.items():
        match = next((normalized_to_original[name] for name in aliases if name in normalized_to_original), None)
        detected[canonical] = match

    return detected


def apply_column_mapping(df: pd.DataFrame, mapping: dict | None = None) -> pd.DataFrame:
    detected = detect_schema(df)
    resolved = {**detected, **(mapping or {})}
    missing = sorted(column for column in REQUIRED_COLUMNS if not resolved.get(column))
    if missing:
        raise UploadValidationError(
            f"Missing required columns: {', '.join(missing)}.",
            code="schema_validation_failed",
        )

    rename_map = {source: target for target, source in resolved.items() if source in df.columns}
    canonical_df = df.rename(columns=rename_map)
    available_columns = [column for column in EXPECTED_COLUMNS if column in canonical_df.columns]
    return canonical_df[available_columns].copy()


def clean_pharmacy_data(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.drop_duplicates().copy()

    cleaned["medicine_name"] = cleaned["medicine_name"].map(normalize_medicine_name)
    cleaned = cleaned[cleaned["medicine_name"] != ""]

    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce")
    cleaned["expiry_date"] = pd.to_datetime(cleaned["expiry_date"], errors="coerce")
    cleaned = cleaned.dropna(subset=["date", "expiry_date"])

    numeric_columns = ["quantity_sold", "current_stock", "purchase_price", "selling_price"]
    for column in numeric_columns:
        if column not in cleaned:
            cleaned[column] = 0
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    cleaned["quantity_sold"] = cleaned["quantity_sold"].fillna(0).clip(lower=0)
    cleaned["current_stock"] = cleaned["current_stock"].fillna(0).clip(lower=0)
    cleaned["purchase_price"] = cleaned["purchase_price"].fillna(cleaned["purchase_price"].median()).fillna(0)
    cleaned["selling_price"] = cleaned["selling_price"].fillna(cleaned["selling_price"].median()).fillna(0)

    if "supplier_name" not in cleaned:
        cleaned["supplier_name"] = "Unknown"
    cleaned["supplier_name"] = cleaned["supplier_name"].fillna("Unknown").astype(str).str.strip().replace("", "Unknown")

    if cleaned.empty:
        raise UploadValidationError("No valid pharmacy rows remained after cleaning.", code="empty_clean_dataset")

    return cleaned.sort_values(["medicine_name", "date"]).reset_index(drop=True)


def parse_and_clean(path: str | Path, mapping: dict | None = None) -> tuple[pd.DataFrame, dict]:
    raw_df = load_pharmacy_file(path)
    detected = detect_schema(raw_df)
    canonical_df = apply_column_mapping(raw_df, mapping)
    return clean_pharmacy_data(canonical_df), detected
