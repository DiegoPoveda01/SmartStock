from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..services.reorder_service import ReorderService
from ..schemas.reorder import ReorderRecommendation

router = APIRouter(prefix="/reorder", tags=["reorder"])

@router.get("/{product_id}", response_model=ReorderRecommendation)
def reorder(product_id: int, db: Session = Depends(get_db)):
    service = ReorderService(db)
    try:
        return service.recommend(product_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")
