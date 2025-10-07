"""Pydantic schemas for Product entity.
Separates concerns between persistence (ORM) and external representation.
"""
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional

class ProductBase(BaseModel):
    name: str = Field(..., max_length=120)
    sku: str = Field(..., max_length=64)
    category: Optional[str] = Field(None, max_length=64)
    current_stock: int = 0
    lead_time_days: int = 7
    reorder_point: Optional[int] = None
    safety_stock: Optional[int] = None
    unit_cost: Optional[float] = None

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=120)
    category: Optional[str] = Field(None, max_length=64)
    current_stock: Optional[int] = None
    lead_time_days: Optional[int] = None
    reorder_point: Optional[int] = None
    safety_stock: Optional[int] = None
    unit_cost: Optional[float] = None

class ProductInDB(ProductBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ProductList(BaseModel):
    items: list[ProductInDB]
    total: int
