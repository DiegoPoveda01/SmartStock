"""Business logic for Products.
Encapsulates validation or future computed fields.
"""
from sqlalchemy.orm import Session
from ..repositories.product_repository import ProductRepository
from ..schemas.product import ProductCreate, ProductUpdate
from .. import models

class ProductService:
    def __init__(self, db: Session):
        self.repo = ProductRepository(db)

    def list_products(self, skip: int = 0, limit: int = 50):
        items = self.repo.list(skip=skip, limit=limit)
        total = self.repo.count()
        return items, total

    def get(self, product_id: int) -> models.Product | None:
        return self.repo.get(product_id)

    def create(self, data: ProductCreate) -> models.Product:
        # Potential business rules: ensure SKU uniqueness handled at repo level or here
        existing = self.repo.get_by_sku(data.sku)
        if existing:
            raise ValueError("SKU already exists")
        return self.repo.create(data)

    def update(self, product_id: int, data: ProductUpdate) -> models.Product:
        product = self.repo.get(product_id)
        if not product:
            raise ValueError("Product not found")
        return self.repo.update(product, data)

    def delete(self, product_id: int) -> None:
        product = self.repo.get(product_id)
        if not product:
            raise ValueError("Product not found")
        self.repo.delete(product)
