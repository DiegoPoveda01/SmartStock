from fastapi import FastAPI
from .core.config import get_settings
from .api.v1 import router as api_router
from .core.init_db import init_db

settings = get_settings()

app = FastAPI(title=settings.app_name)

@app.on_event("startup")
def on_startup():
    # Ensure tables exist (temporary until Alembic introduced)
    init_db()

app.include_router(api_router)

@app.get("/")
async def root():
    return {"message": "SmartStock API", "environment": settings.environment}
