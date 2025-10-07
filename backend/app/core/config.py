from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache

class Settings(BaseSettings):
    app_name: str = "SmartStock API"
    environment: str = Field(default="dev")
    debug: bool = True

    database_url: str = Field(
        default="postgresql+psycopg2://user:password@localhost:5432/smartstock",
        description="SQLAlchemy compatible database URL"
    )

    # Forecast defaults
    forecast_horizon_days: int = 30
    min_history_points: int = 14

    model_cache_dir: str = "models_cache"

    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache
def get_settings() -> Settings:
    return Settings()
