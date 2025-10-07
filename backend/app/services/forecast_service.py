"""Service layer for forecasting integration with repositories."""
from sqlalchemy.orm import Session
from ..repositories.sale_repository import SaleRepository
from ..forecasting import ForecastManager
import pandas as pd
from ..schemas.forecast import ForecastResponse, ForecastPoint

class ForecastService:
    def __init__(self, db: Session, manager: ForecastManager | None = None):
        self.db = db
        self.sales_repo = SaleRepository(db)
        self.manager = manager or ForecastManager()

    def forecast_product(self, product_id: int, horizon_days: int = 30) -> ForecastResponse:
        sales = self.sales_repo.list_by_product(product_id, limit=2000)
        if not sales:
            # No data: empty naive zero forecast handled by manager with empty df
            history_df = pd.DataFrame(columns=["date", "y"])
        else:
            data = [
                {"date": s.sale_date, "y": s.quantity}
                for s in sales
            ]
            history_df = pd.DataFrame(data).sort_values("date")
        result = self.manager.forecast(product_id, history_df, horizon_days=horizon_days)
        points = [ForecastPoint(date=row.date.date() if hasattr(row.date, 'date') else row.date, yhat=float(row.yhat)) for row in result.forecast.itertuples(index=False)]
        return ForecastResponse(
            product_id=product_id,
            model_name=result.model_name,
            points=points,
            metadata=result.metadata
        )
