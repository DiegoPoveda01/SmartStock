"""Pydantic schemas for Sale entity."""
from datetime import date
from pydantic import BaseModel, Field
from typing import Optional

class SaleBase(BaseModel):
    product_id: int
    sale_date: date
    quantity: int = Field(..., gt=0)
    revenue: Optional[float] = None

class SaleCreate(SaleBase):
    pass

class SaleInDB(SaleBase):
    id: int

    class Config:
        from_attributes = True

class SalesBulkCreate(BaseModel):
    sales: list[SaleCreate]
