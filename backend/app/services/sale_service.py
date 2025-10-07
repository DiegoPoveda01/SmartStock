"""Business logic for Sales."""
from sqlalchemy.orm import Session
from ..repositories.sale_repository import SaleRepository
from ..schemas.sale import SaleCreate, SalesBulkCreate
from .. import models

class SaleService:
    def __init__(self, db: Session):
        self.repo = SaleRepository(db)

    def create(self, data: SaleCreate) -> models.Sale:
        return self.repo.create(data)

    def bulk_create(self, bulk: SalesBulkCreate) -> int:
        return self.repo.bulk_create(bulk.sales)

    def list_by_product(self, product_id: int, limit: int = 365):
        return self.repo.list_by_product(product_id, limit=limit)
