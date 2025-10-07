"""Schemas related to forecast responses."""
from datetime import date
from pydantic import BaseModel
from typing import List, Optional

class ForecastPoint(BaseModel):
    date: date
    yhat: float

class ForecastResponse(BaseModel):
    product_id: int
    model_name: str
    points: List[ForecastPoint]
    metadata: Optional[dict] = None
