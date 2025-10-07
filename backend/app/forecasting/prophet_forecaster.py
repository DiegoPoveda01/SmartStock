"""Prophet implementation of forecaster.
Uses fbprophet/prophet library for time series with trend & seasonality.
"""
from __future__ import annotations
import pandas as pd
from .base import BaseForecaster, ForecastResult
import logging

logger = logging.getLogger(__name__)

try:
    from prophet import Prophet  # type: ignore
    _PROPHET_AVAILABLE = True
except Exception as e:  # pragma: no cover
    logger.warning("Prophet not available: %s", e)
    _PROPHET_AVAILABLE = False

class ProphetForecaster(BaseForecaster):
    model_name = "prophet"

    def __init__(self):
        super().__init__()
        self.model: Prophet | None = None

    def fit(self, df: pd.DataFrame) -> None:
        if not _PROPHET_AVAILABLE:
            raise RuntimeError("Prophet library not installed")
        # Prophet expects ds, y
        work = df.rename(columns={"date": "ds", "y": "y"}).copy()
        self.model = Prophet(daily_seasonality=True, weekly_seasonality=True)
        self.model.fit(work)
        self._fitted = True
        self._trained_rows = len(df)
        self._last_date = df["date"].max()

    def predict(self, horizon_days: int) -> ForecastResult:
        if not self._fitted or self.model is None:
            raise RuntimeError("Model not fitted")
        future = self.model.make_future_dataframe(periods=horizon_days)
        fc = self.model.predict(future)
        out = fc.tail(horizon_days)[["ds", "yhat"]].rename(columns={"ds": "date"})
        return ForecastResult(out, self.model_name, metadata={"trained_rows": self._trained_rows})
