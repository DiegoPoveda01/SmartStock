from fastapi import APIRouter
from .products import router as products_router
from .sales import router as sales_router
from .forecast import router as forecast_router
from .reorder import router as reorder_router
from .metrics import router as metrics_router

router = APIRouter(prefix="/api/v1")

@router.get("/health")
def health():
    return {"status": "ok"}

router.include_router(products_router)
router.include_router(sales_router)
router.include_router(forecast_router)
router.include_router(reorder_router)
router.include_router(metrics_router)
