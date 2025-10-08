from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import List

class Settings(BaseSettings):
    app_name: str = "SmartStock API"
    environment: str = Field(default="dev")
    debug: bool = True
    
    # Security
    secret_key: str = Field(default="dev-secret-key-change-in-production")
    
    # CORS
    cors_origins: List[str] = Field(default=["http://localhost:3000", "http://localhost:5173"])
    
    # Database
    database_url: str = Field(
        default="postgresql+psycopg2://user:password@localhost:5432/smartstock",
        description="SQLAlchemy compatible database URL"
    )
    
    # ML Configuration
    prophet_seasonality_mode: str = Field(default="multiplicative")
    arima_max_p: int = Field(default=3)
    arima_max_d: int = Field(default=2)
    arima_max_q: int = Field(default=3)
    safety_stock_z_score: float = Field(default=1.96)
    
    # Cache Configuration
    forecast_cache_hours: int = Field(default=24)
    model_cache_enabled: bool = Field(default=True)
    cache_dir: str = Field(default="models_cache", alias="model_cache_dir")
    
    # Database Pool
    sqlalchemy_pool_size: int = Field(default=10)
    sqlalchemy_max_overflow: int = Field(default=20)

    # Forecast defaults
    forecast_horizon_days: int = 30
    min_history_points: int = 14

    class Config:
        env_file = ".env"
        protected_namespaces = ('settings_',)

    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache
def get_settings() -> Settings:
    return Settings()
