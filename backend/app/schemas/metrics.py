"""Schemas for system metrics and statistics."""
from datetime import date
from pydantic import BaseModel
from typing import Optional, List

class ProductMetric(BaseModel):
    product_id: int
    product_name: str
    last_sale_date: Optional[date] = None
    total_sales_30d: int
    has_cached_model: bool
    model_type: Optional[str] = None

class SystemMetrics(BaseModel):
    total_products: int
    total_sales_30d: int
    unique_products_sold_30d: int
    cached_models_count: int
    last_sale_date: Optional[date] = None
    product_metrics: List[ProductMetric]
    
class MetricsResponse(BaseModel):
    system: SystemMetrics
    generated_at: str