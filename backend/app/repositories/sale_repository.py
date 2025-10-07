"""Repository layer for Sale."""
from sqlalchemy.orm import Session
from sqlalchemy import select
from .. import models
from ..schemas.sale import SaleCreate

class SaleRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, sale_id: int) -> models.Sale | None:
        return self.db.get(models.Sale, sale_id)

    def list_by_product(self, product_id: int, limit: int = 365):
        stmt = (
            select(models.Sale)
            .where(models.Sale.product_id == product_id)
            .order_by(models.Sale.sale_date.desc())
            .limit(limit)
        )
        return list(self.db.scalars(stmt))

    def bulk_create(self, sales: list[SaleCreate]) -> int:
        entities = [models.Sale(**s.model_dump()) for s in sales]
        self.db.add_all(entities)
        self.db.commit()
        return len(entities)

    def create(self, data: SaleCreate) -> models.Sale:
        entity = models.Sale(**data.model_dump())
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity
