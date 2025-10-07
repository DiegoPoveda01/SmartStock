from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..services.product_service import ProductService
from ..schemas.product import ProductCreate, ProductUpdate, ProductInDB, ProductList

router = APIRouter(prefix="/products", tags=["products"])

@router.get("/", response_model=ProductList)
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    service = ProductService(db)
    items, total = service.list_products(skip=skip, limit=limit)
    return {"items": items, "total": total}

@router.post("/", response_model=ProductInDB, status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    service = ProductService(db)
    try:
        return service.create(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{product_id}", response_model=ProductInDB)
def get_product(product_id: int, db: Session = Depends(get_db)):
    service = ProductService(db)
    product = service.get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.put("/{product_id}", response_model=ProductInDB)
def update_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    service = ProductService(db)
    try:
        return service.update(product_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404 if "not found" in str(e).lower() else 400, detail=str(e))

@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    service = ProductService(db)
    try:
        service.delete(product_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Product not found")
    return None
