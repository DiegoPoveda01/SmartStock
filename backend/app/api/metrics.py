"""Metrics endpoint for system statistics and monitoring."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..services.metrics_service import MetricsService
from ..schemas.metrics import MetricsResponse

router = APIRouter(prefix="/metrics", tags=["metrics"])

@router.get("/", response_model=MetricsResponse)
def get_metrics(db: Session = Depends(get_db)):
    """
    Get comprehensive system metrics including:
    - Total products and sales statistics
    - Cached forecast models by product
    - Product-level sales activity
    - Last sale dates and activity indicators
    
    Useful for monitoring system health and data freshness.
    """
    try:
        service = MetricsService(db)
        return service.generate_metrics()
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")