from __future__ import annotations

from dataclasses import dataclass
from math import ceil

import numpy as np
import pandas as pd

try:
    from prophet import Prophet
except Exception:  # pragma: no cover - optional runtime dependency can fail on slim systems
    Prophet = None

try:
    from sklearn.ensemble import RandomForestRegressor
    from xgboost import XGBRegressor
except Exception:  # pragma: no cover
    RandomForestRegressor = None
    XGBRegressor = None


@dataclass(frozen=True)
class ForecastPoint:
    medicine_name: str
    date: str
    horizon_days: int
    predicted_quantity: float


def _daily_series(df: pd.DataFrame, medicine_name: str) -> pd.Series:
    subset = df[df["medicine_name"] == medicine_name]
    series = (
        subset.groupby(pd.Grouper(key="date", freq="D"))["quantity_sold"]
        .sum()
        .asfreq("D")
        .fillna(0)
    )
    return series


def _fallback_forecast(series: pd.Series, horizon: int) -> np.ndarray:
    window = min(14, max(1, len(series)))
    recent_mean = float(series.tail(window).mean()) if len(series) else 0.0
    trend = 0.0
    if len(series) >= 7:
        trend = float(series.tail(7).mean() - series.head(min(7, len(series))).mean()) / max(len(series), 1)
    forecast = [max(0.0, recent_mean + trend * step) for step in range(1, horizon + 1)]
    return np.array(forecast)


def _prophet_forecast(series: pd.Series, horizon: int) -> np.ndarray | None:
    if Prophet is None or len(series) < 14:
        return None
    prophet_df = series.reset_index()
    prophet_df.columns = ["ds", "y"]
    try:
        model = Prophet(daily_seasonality=False, weekly_seasonality=True, yearly_seasonality=False)
        model.fit(prophet_df)
        future = model.make_future_dataframe(periods=horizon, freq="D")
        predicted = model.predict(future).tail(horizon)["yhat"].clip(lower=0)
        return predicted.to_numpy()
    except Exception:
        return None


def _xgboost_forecast(series: pd.Series, horizon: int) -> np.ndarray | None:
    if XGBRegressor is None or RandomForestRegressor is None or len(series) < 21:
        return None

    frame = pd.DataFrame({"y": series.to_numpy()})
    for lag in (1, 2, 3, 7, 14):
        frame[f"lag_{lag}"] = frame["y"].shift(lag)
    frame["rolling_7"] = frame["y"].rolling(7).mean().shift(1)
    frame = frame.dropna()
    if len(frame) < 10:
        return None

    x = frame.drop(columns=["y"])
    y = frame["y"]
    try:
        model = XGBRegressor(
            objective="reg:squarederror",
            n_estimators=80,
            max_depth=3,
            learning_rate=0.08,
            subsample=0.9,
            random_state=42,
        )
        model.fit(x, y)
    except Exception:
        model = RandomForestRegressor(n_estimators=80, random_state=42)
        model.fit(x, y)

    history = list(series.to_numpy(dtype=float))
    predictions: list[float] = []
    for _ in range(horizon):
        features = {
            "lag_1": history[-1],
            "lag_2": history[-2],
            "lag_3": history[-3],
            "lag_7": history[-7],
            "lag_14": history[-14],
            "rolling_7": float(np.mean(history[-7:])),
        }
        prediction = max(0.0, float(model.predict(pd.DataFrame([features]))[0]))
        predictions.append(prediction)
        history.append(prediction)
    return np.array(predictions)


def forecast_medicine_demand(df: pd.DataFrame, horizons: tuple[int, ...] = (7, 30)) -> list[dict]:
    results: list[ForecastPoint] = []
    max_horizon = max(horizons)

    for medicine_name in sorted(df["medicine_name"].unique()):
        series = _daily_series(df, medicine_name)
        predicted = _prophet_forecast(series, max_horizon)
        if predicted is None:
            predicted = _xgboost_forecast(series, max_horizon)
        if predicted is None:
            predicted = _fallback_forecast(series, max_horizon)

        last_date = series.index.max()
        for horizon in horizons:
            horizon_total = float(np.sum(predicted[:horizon]))
            results.append(
                ForecastPoint(
                    medicine_name=medicine_name,
                    date=(last_date + pd.Timedelta(days=horizon)).date().isoformat(),
                    horizon_days=horizon,
                    predicted_quantity=ceil(horizon_total * 100) / 100,
                )
            )

    return [point.__dict__ for point in results]
