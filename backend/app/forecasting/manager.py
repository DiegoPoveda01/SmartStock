"""ForecastManager orchestrates training, caching and fallback logic.

Usage:
    manager = ForecastManager(cache_dir=Path('models_cache'))
    result = manager.forecast(product_id=1, history_df=df, horizon_days=30)
"""
from __future__ import annotations
import pandas as pd
from pathlib import Path
import logging
from hashlib import md5
from .base import BaseForecaster, ForecastResult
from .prophet_forecaster import ProphetForecaster, _PROPHET_AVAILABLE
from .arima_forecaster import ArimaForecaster, _ARIMA_AVAILABLE
import json

logger = logging.getLogger(__name__)

class ForecastManager:
    def __init__(self, cache_dir: str = "models_cache", min_points: int = 14):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.min_points = min_points

    def _hash_history(self, df: pd.DataFrame) -> str:
        if df.empty:
            return "empty"
        meta = f"{len(df)}|{df['date'].max()}"
        return md5(meta.encode()).hexdigest()

    def _model_path(self, product_id: int, model_name: str) -> Path:
        return self.cache_dir / f"product_{product_id}_{model_name}.pkl"

    def _meta_path(self, product_id: int, model_name: str) -> Path:
        return self.cache_dir / f"product_{product_id}_{model_name}.json"

    def _load_cached(self, product_id: int, model_name: str, history_hash: str) -> BaseForecaster | None:
        mp = self._model_path(product_id, model_name)
        meta_file = self._meta_path(product_id, model_name)
        if not mp.exists() or not meta_file.exists():
            return None
        try:
            with open(meta_file, 'r') as f:
                meta = json.load(f)
            if meta.get('history_hash') != history_hash:
                return None
            forecaster = BaseForecaster.load(mp)  # type: ignore
            if not forecaster.is_fitted:
                return None
            logger.info("Loaded cached %s model for product %s", model_name, product_id)
            return forecaster
        except Exception as e:  # pragma: no cover
            logger.warning("Failed to load cached model %s: %s", model_name, e)
            return None

    def _save_model(self, product_id: int, model: BaseForecaster, model_name: str, history_hash: str):
        mp = self._model_path(product_id, model_name)
        model.save(mp)
        meta = {"history_hash": history_hash}
        with open(self._meta_path(product_id, model_name), 'w') as f:
            json.dump(meta, f)

    def _train_with(self, cls, df: pd.DataFrame):
        model: BaseForecaster = cls()
        model.fit(df)
        return model

    def forecast(self, product_id: int, history_df: pd.DataFrame, horizon_days: int = 30) -> ForecastResult:
        """Produce forecast with fallback logic.

        history_df must have columns ['date','y'] sorted ascending.
        """
        if history_df.empty or len(history_df) < self.min_points:
            # naive mean forecast
            logger.info("Insufficient history for product %s, using naive mean", product_id)
            if history_df.empty:
                future_dates = pd.date_range(start=pd.Timestamp.today().normalize(), periods=horizon_days)
                forecast = pd.DataFrame({"date": future_dates, "yhat": [0]*horizon_days})
                return ForecastResult(forecast, "naive", metadata={"reason": "no data"})
            mean_val = history_df['y'].mean()
            last_date = history_df['date'].max()
            future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=horizon_days)
            forecast = pd.DataFrame({"date": future_dates, "yhat": [mean_val]*horizon_days})
            return ForecastResult(forecast, "naive_mean", metadata={"reason": "short history"})

        history_hash = self._hash_history(history_df)
        candidates = []
        if _PROPHET_AVAILABLE:
            candidates.append(ProphetForecaster)
        if _ARIMA_AVAILABLE:
            candidates.append(ArimaForecaster)

        errors = {}
        for cls in candidates:
            model_name = cls.model_name  # type: ignore
            cached = self._load_cached(product_id, model_name, history_hash)
            if cached:
                try:
                    return cached.predict(horizon_days)
                except Exception as e:  # pragma: no cover
                    logger.warning("Cached model %s failed predict: %s", model_name, e)
            # Train new
            try:
                logger.info("Training %s model for product %s", model_name, product_id)
                model = self._train_with(cls, history_df)
                result = model.predict(horizon_days)
                self._save_model(product_id, model, model_name, history_hash)
                return result
            except Exception as e:
                errors[model_name] = str(e)
                logger.warning("Model %s failed: %s", model_name, e)
                continue

        # Fallback naive if all fail
        logger.error("All models failed for product %s, using naive mean. Errors: %s", product_id, errors)
        mean_val = history_df['y'].mean()
        last_date = history_df['date'].max()
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=horizon_days)
        forecast = pd.DataFrame({"date": future_dates, "yhat": [mean_val]*horizon_days})
        return ForecastResult(forecast, "naive_mean", metadata={"errors": errors})
