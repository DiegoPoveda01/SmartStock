"""Service for generating system and product metrics."""
from __future__ import annotations
import logging
from datetime import date, datetime, timedelta
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import func, select, distinct
from ..core.config import get_settings
from ..models import Product, Sale
from ..schemas.metrics import SystemMetrics, ProductMetric, MetricsResponse

logger = logging.getLogger(__name__)

class MetricsService:
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.cache_dir = Path(self.settings.model_cache_dir)

    def _get_cached_models_info(self) -> dict[int, str]:
        """Get information about cached forecast models by product."""
        if not self.cache_dir.exists():
            return {}
        
        cached_models = {}
        try:
            for file_path in self.cache_dir.glob("product_*_*.pkl"):
                # Parse filename: product_{id}_{model_name}.pkl
                parts = file_path.stem.split('_')
                if len(parts) >= 3 and parts[0] == 'product':
                    try:
                        product_id = int(parts[1])
                        model_name = '_'.join(parts[2:])
                        cached_models[product_id] = model_name
                    except ValueError:
                        continue
        except Exception as e:
            logger.warning("Error reading cached models: %s", e)
        
        return cached_models

    def _get_sales_last_30_days(self) -> dict:
        """Get sales statistics for last 30 days."""
        cutoff_date = date.today() - timedelta(days=30)
        
        # Total sales count and unique products
        total_sales_stmt = (
            select(func.sum(Sale.quantity))
            .where(Sale.sale_date >= cutoff_date)
        )
        total_sales = self.db.scalar(total_sales_stmt) or 0
        
        unique_products_stmt = (
            select(func.count(distinct(Sale.product_id)))
            .where(Sale.sale_date >= cutoff_date)
        )
        unique_products = self.db.scalar(unique_products_stmt) or 0
        
        return {
            "total_sales": int(total_sales),
            "unique_products": int(unique_products)
        }

    def _get_product_metrics(self, cached_models: dict[int, str]) -> list[ProductMetric]:
        """Get metrics for each product."""
        products = self.db.query(Product).all()
        product_metrics = []
        cutoff_date = date.today() - timedelta(days=30)
        
        for product in products:
            # Get last sale date
            last_sale_stmt = (
                select(func.max(Sale.sale_date))
                .where(Sale.product_id == product.id)
            )
            last_sale_date = self.db.scalar(last_sale_stmt)
            
            # Get sales count in last 30 days
            sales_30d_stmt = (
                select(func.sum(Sale.quantity))
                .where(Sale.product_id == product.id)
                .where(Sale.sale_date >= cutoff_date)
            )
            sales_30d = self.db.scalar(sales_30d_stmt) or 0
            
            # Check cached model
            has_cached = product.id in cached_models
            model_type = cached_models.get(product.id) if has_cached else None
            
            metric = ProductMetric(
                product_id=product.id,
                product_name=product.name,
                last_sale_date=last_sale_date,
                total_sales_30d=int(sales_30d),
                has_cached_model=has_cached,
                model_type=model_type
            )
            product_metrics.append(metric)
        
        return product_metrics

    def generate_metrics(self) -> MetricsResponse:
        """Generate comprehensive system metrics."""
        try:
            # Get basic counts
            total_products = self.db.query(Product).count()
            
            # Get cached models info
            cached_models = self._get_cached_models_info()
            cached_count = len(cached_models)
            
            # Get sales statistics
            sales_stats = self._get_sales_last_30_days()
            
            # Get overall last sale date
            last_sale_stmt = select(func.max(Sale.sale_date))
            last_sale_date = self.db.scalar(last_sale_stmt)
            
            # Get product-level metrics
            product_metrics = self._get_product_metrics(cached_models)
            
            system_metrics = SystemMetrics(
                total_products=total_products,
                total_sales_30d=sales_stats["total_sales"],
                unique_products_sold_30d=sales_stats["unique_products"],
                cached_models_count=cached_count,
                last_sale_date=last_sale_date,
                product_metrics=product_metrics
            )
            
            return MetricsResponse(
                system=system_metrics,
                generated_at=datetime.utcnow().isoformat() + "Z"
            )
            
        except Exception as e:
            logger.error("Error generating metrics: %s", e)
            raise RuntimeError(f"Failed to generate metrics: {e}")