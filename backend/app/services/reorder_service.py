"""Service computing reorder recommendations based on forecast + safety stock.
Formula:
    recommended = max(0, demand_lead_time + safety_stock - current_stock)
Safety stock:
    safety_stock = z * std(errors)
Where errors are residuals (actual - forecast) over recent history if available.
Fallbacks:
    - If no residual info: use 0.5 * mean_daily_demand * lead_time * uncertainty_factor(=0.5)
"""
from __future__ import annotations
from sqlalchemy.orm import Session
from .forecast_service import ForecastService
from .product_service import ProductService
from ..schemas.reorder import ReorderRecommendation
from ..repositories.sale_repository import SaleRepository
import pandas as pd
import math

Z_VALUE = 1.65  # ~95% one-sided service level

class ReorderService:
    def __init__(self, db: Session):
        self.db = db
        self.forecast_service = ForecastService(db)
        self.product_service = ProductService(db)
        self.sale_repo = SaleRepository(db)

    def _compute_residual_std(self, product_id: int, horizon_days: int = 30) -> float | None:
        sales = self.sale_repo.list_by_product(product_id, limit=400)
        if len(sales) < 20:
            return None
        # Build history
        df = pd.DataFrame([
            {"date": s.sale_date, "y": s.quantity} for s in sales
        ]).sort_values("date")
        # Use last N-forecast_horizon to simulate residuals with naive mean baseline
        # (More advanced: store forecast history; simplified here)
        mean_val = df['y'].mean()
        residuals = df['y'] - mean_val
        return float(residuals.std()) if residuals.std() > 0 else None

    def recommend(self, product_id: int) -> ReorderRecommendation:
        product = self.product_service.get(product_id)
        if not product:
            raise ValueError("Product not found")
        horizon = product.lead_time_days if product.lead_time_days > 0 else 7
        forecast = self.forecast_service.forecast_product(product_id, horizon_days=horizon)
        expected_demand_lead_time = sum(p.yhat for p in forecast.points)

        residual_std = self._compute_residual_std(product_id, horizon_days=horizon)
        if residual_std is not None:
            safety_stock = Z_VALUE * residual_std
            rationale = "Safety stock basado en desviación estándar de residuales (aprox)."
        else:
            # Fallback: half mean demand * lead time * 0.5 factor
            sales = self.sale_repo.list_by_product(product_id, limit=180)
            if sales:
                avg_daily = sum(s.quantity for s in sales) / len(sales)
            else:
                avg_daily = 0
            safety_stock = 0.5 * avg_daily * horizon * 0.5
            rationale = "Fallback: safety stock heurístico (datos insuficientes para residuales)."

        recommended = max(0, math.ceil(expected_demand_lead_time + safety_stock - product.current_stock))
        return ReorderRecommendation(
            product_id=product.id,
            current_stock=product.current_stock,
            lead_time_days=product.lead_time_days,
            model_name=forecast.model_name,
            safety_stock=round(safety_stock, 2),
            expected_demand_lead_time=round(expected_demand_lead_time, 2),
            recommended_qty=int(recommended),
            rationale=rationale,
            metadata={"forecast_points": len(forecast.points)}
        )

"""Helper removed: using math.ceil directly."""
