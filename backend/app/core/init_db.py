"""Utility script to initialize database tables using SQLAlchemy metadata.
In production this would be replaced by Alembic migrations once schema stabilizes.
"""
from .database import engine, Base
import logging

logger = logging.getLogger(__name__)

def init_db():
    """Create all tables if they do not exist."""
    logger.info("Creating database tables (if not exist)...")
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    init_db()
    print("DB initialized.")