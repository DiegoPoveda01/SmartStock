"""Repository layer for Product.
Abstracts direct DB access to keep services focused on business logic.
"""
from sqlalchemy.orm import Session
from sqlalchemy import select
from .. import models
from ..schemas.product import ProductCreate, ProductUpdate

class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, product_id: int) -> models.Product | None:
        return self.db.get(models.Product, product_id)

    def get_by_sku(self, sku: str) -> models.Product | None:
        stmt = select(models.Product).where(models.Product.sku == sku)
        return self.db.scalar(stmt)

    def list(self, skip: int = 0, limit: int = 50) -> list[models.Product]:
        stmt = select(models.Product).offset(skip).limit(limit)
        return list(self.db.scalars(stmt))

    def count(self) -> int:
        stmt = select(models.Product)
        return len(list(self.db.scalars(stmt)))

    def create(self, data: ProductCreate) -> models.Product:
        entity = models.Product(**data.model_dict())
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def update(self, product: models.Product, data: ProductUpdate) -> models.Product:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def delete(self, product: models.Product) -> None:
        self.db.delete(product)
        self.db.commit()
