from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..services.sale_service import SaleService
from ..schemas.sale import SaleCreate, SaleInDB, SalesBulkCreate

router = APIRouter(prefix="/sales", tags=["sales"])

@router.post("/", response_model=SaleInDB, status_code=201)
def create_sale(data: SaleCreate, db: Session = Depends(get_db)):
    service = SaleService(db)
    return service.create(data)

@router.post("/bulk", status_code=201)
def bulk_sales(bulk: SalesBulkCreate, db: Session = Depends(get_db)):
    service = SaleService(db)
    count = service.bulk_create(bulk)
    return {"inserted": count}

@router.get("/by_product/{product_id}")
def list_sales(product_id: int, limit: int = Query(365, ge=1, le=2000), db: Session = Depends(get_db)):
    service = SaleService(db)
    return service.list_by_product(product_id, limit=limit)
