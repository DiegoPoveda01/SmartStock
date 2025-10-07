from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..services.forecast_service import ForecastService
from ..schemas.forecast import ForecastResponse
from ..repositories.product_repository import ProductRepository

router = APIRouter(prefix="/forecast", tags=["forecast"])

@router.get("/{product_id}", response_model=ForecastResponse)
def forecast_product(
    product_id: int,
    days: int = Query(30, ge=1, le=120),
    db: Session = Depends(get_db)
):
    # Validate product exists
    product_repo = ProductRepository(db)
    if not product_repo.get(product_id):
        raise HTTPException(status_code=404, detail="Product not found")
    service = ForecastService(db)
    return service.forecast_product(product_id, horizon_days=days)
