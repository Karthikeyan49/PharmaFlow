from __future__ import annotations

from math import ceil

import pandas as pd

try:
    import optuna
except Exception:  # pragma: no cover
    optuna = None


def _latest_stock(group: pd.DataFrame) -> float:
    ordered = group.sort_values("date")
    return float(ordered.iloc[-1]["current_stock"])


def _avg_daily_sales(group: pd.DataFrame) -> float:
    daily = group.groupby(pd.Grouper(key="date", freq="D"))["quantity_sold"].sum()
    active_days = max(1, (daily.index.max() - daily.index.min()).days + 1) if len(daily) else 1
    return float(daily.sum() / active_days)


def _service_level_days(avg_daily_sales: float, base_days: int) -> int:
    if optuna is None or avg_daily_sales <= 0:
        return base_days

    def objective(trial: optuna.Trial) -> float:
        days = trial.suggest_int("days", 7, 30)
        holding_cost = days * avg_daily_sales * 0.02
        stockout_penalty = max(0, 14 - days) * avg_daily_sales * 0.2
        return holding_cost + stockout_penalty

    study = optuna.create_study(direction="minimize")
    study.optimize(objective, n_trials=12, show_progress_bar=False)
    return int(study.best_params["days"])


def calculate_reorder_recommendations(
    df: pd.DataFrame,
    *,
    low_stock_days_threshold: int = 7,
    target_service_level_days: int = 14,
) -> list[dict]:
    recommendations: list[dict] = []

    for medicine_name, group in df.groupby("medicine_name"):
        current_stock = _latest_stock(group)
        avg_daily_sales = _avg_daily_sales(group)
        days_left = float("inf") if avg_daily_sales == 0 else current_stock / avg_daily_sales
        service_days = _service_level_days(avg_daily_sales, target_service_level_days)
        target_stock = avg_daily_sales * service_days
        suggested_quantity = max(0, ceil(target_stock - current_stock))
        movement = "slow_moving"
        if avg_daily_sales >= 10:
            movement = "fast_moving"
        elif avg_daily_sales >= 3:
            movement = "normal"

        recommendations.append(
            {
                "medicine_name": medicine_name,
                "current_stock": round(current_stock, 2),
                "avg_daily_sales": round(avg_daily_sales, 2),
                "days_left": None if days_left == float("inf") else round(days_left, 2),
                "reorder_now": days_left <= low_stock_days_threshold,
                "suggested_reorder_quantity": suggested_quantity,
                "movement": movement,
                "target_service_level_days": service_days,
            }
        )

    return sorted(recommendations, key=lambda item: (not item["reorder_now"], item["medicine_name"]))
