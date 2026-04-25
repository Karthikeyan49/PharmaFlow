# ML Pipeline

## Input

The canonical input fields are:

- `date`
- `medicine_name`
- `quantity_sold`
- `current_stock`
- `expiry_date`
- `supplier_name`
- `purchase_price`
- `selling_price`

## Schema Detection

The preprocessing module normalizes source column names and matches common aliases such as `Sale Date`, `Drug Name`, `Qty Sold`, `Stock`, `Expiry`, `Vendor`, `Cost`, and `MRP`. Users can override detection through the frontend column mapping UI.

## Cleaning

Cleaning steps:

- Remove duplicate rows.
- Normalize medicine names with whitespace cleanup and title casing.
- Coerce `date` and `expiry_date` into timestamps.
- Coerce quantity, stock, purchase price, and selling price into numeric values.
- Fill missing quantity/stock values with zero.
- Fill missing prices with median fallback and then zero.
- Fill missing supplier names with `Unknown`.
- Drop rows without valid medicine, sale date, or expiry date.

## Forecast Logic

The forecast engine produces 7-day and 30-day medicine-level demand forecasts.

Model strategy:

1. Prophet is attempted for medicines with enough daily history.
2. XGBoost regression with lag features is attempted when there is enough training data.
3. A rolling average with trend fallback is used for sparse histories.

Forecast output includes medicine, horizon, forecast date, and predicted quantity.

## Reorder Logic

For each medicine:

```text
avg_daily_sales = total quantity sold / active sales days
days_left = current_stock / avg_daily_sales
suggested_reorder_quantity = target_stock - current_stock
```

Reorder is recommended when `days_left <= LOW_STOCK_DAYS_THRESHOLD`. The default threshold is 7 days. Optuna is used to tune target service-level days when available.

## Expiry Logic

The expiry engine identifies medicines expiring within 30 days. It estimates projected sales before expiry and calculates unsold units at risk:

```text
unsold_units_at_risk = current_stock - projected_sales_before_expiry
```

Risk levels:

- `expired`
- `high`
- `watch`

## Fast and Slow Movement

Movement is based on average daily sales:

- `fast_moving`: at least 10 units/day
- `normal`: at least 3 units/day
- `slow_moving`: below 3 units/day
