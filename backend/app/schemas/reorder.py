"""Schemas for reorder recommendation responses."""
from pydantic import BaseModel
from typing import Optional

class ReorderRecommendation(BaseModel):
    product_id: int
    current_stock: int
    lead_time_days: int
    model_name: str
    safety_stock: float
    expected_demand_lead_time: float
    recommended_qty: int
    rationale: str
    metadata: Optional[dict] = None
