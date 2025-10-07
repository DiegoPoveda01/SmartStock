"""Base abstractions for forecasting models.
Defines a common interface to ensure interchangeability of model implementations.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict
import pandas as pd
import pathlib
import pickle
import logging

logger = logging.getLogger(__name__)

class ForecastResult:
    """Container for forecast output.

    Attributes:
        forecast: DataFrame with columns [date, yhat]
        model_name: identifier of model used
        metadata: dict of ancillary information (e.g., training_period, error_metrics)
    """
    def __init__(self, forecast: pd.DataFrame, model_name: str, metadata: Dict[str, Any] | None = None):
        self.forecast = forecast
        self.model_name = model_name
        self.metadata = metadata or {}

class BaseForecaster(ABC):
    model_name: str = "base"

    def __init__(self):
        self._fitted = False
        self._trained_rows = 0
        self._last_date = None

    @abstractmethod
    def fit(self, df: pd.DataFrame) -> None:
        """Fit model on dataframe with columns ['date','y']"""

    @abstractmethod
    def predict(self, horizon_days: int) -> ForecastResult:
        """Generate forecast horizon_days ahead."""

    def save(self, path: pathlib.Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(self, f)
        logger.debug("Saved model %s at %s", self.model_name, path)

    @classmethod
    def load(cls, path: pathlib.Path) -> "BaseForecaster":
        with open(path, "rb") as f:
            obj = pickle.load(f)
        return obj

    @property
    def is_fitted(self) -> bool:
        return self._fitted
