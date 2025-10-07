"""ARIMA forecaster using statsmodels."""
from __future__ import annotations
import pandas as pd
from .base import BaseForecaster, ForecastResult
import logging

logger = logging.getLogger(__name__)

try:
    from statsmodels.tsa.arima.model import ARIMA  # type: ignore
    _ARIMA_AVAILABLE = True
except Exception as e:  # pragma: no cover
    logger.warning("ARIMA not available: %s", e)
    _ARIMA_AVAILABLE = False

class ArimaForecaster(BaseForecaster):
    model_name = "arima"

    def __init__(self):
        super().__init__()
        self._fit_res = None

    def fit(self, df: pd.DataFrame) -> None:
        if not _ARIMA_AVAILABLE:
            raise RuntimeError("statsmodels ARIMA not installed")
        # Basic order heuristic: (1,1,1)
        model = ARIMA(df['y'], order=(1,1,1))
        self._fit_res = model.fit()
        self._fitted = True
        self._trained_rows = len(df)
        self._last_date = df["date"].max()

    def predict(self, horizon_days: int) -> ForecastResult:
        if not self._fitted or self._fit_res is None:
            raise RuntimeError("Model not fitted")
        pred = self._fit_res.forecast(steps=horizon_days)
        last_date = self._last_date
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=horizon_days)
        out = pd.DataFrame({"date": future_dates, "yhat": pred})
        return ForecastResult(out, self.model_name, metadata={"trained_rows": self._trained_rows})
