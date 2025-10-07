"""Test configuration and shared fixtures."""
import os
import tempfile
from pathlib import Path
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from httpx import AsyncClient, ASGITransport

# Import our app components
from backend.app.core.database import Base, get_db
from backend.app.main import app
from backend.app.models import Product, Sale

TEST_DB_PATH = Path(__file__).parent / "test.db"

@pytest.fixture(scope="session", autouse=True)
def _set_test_env():
    """Set environment variables for testing."""
    os.environ.setdefault("ENVIRONMENT", "test")
    os.environ.setdefault("MODEL_CACHE_DIR", str(Path(tempfile.gettempdir()) / "models_cache_test"))
    yield

@pytest.fixture(scope="session")
def engine():
    """Create test database engine."""
    url = f"sqlite:///{TEST_DB_PATH}"
    eng = create_engine(url, connect_args={"check_same_thread": False}, future=True)
    Base.metadata.create_all(bind=eng)
    yield eng
    Base.metadata.drop_all(bind=eng)
    try:
        TEST_DB_PATH.unlink(missing_ok=True)
    except Exception:
        pass

@pytest.fixture
def db_session(engine):
    """Create test database session."""
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()

@pytest.fixture
async def client(db_session):
    """Create test client with overridden database dependency."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app, lifespan="on")
    
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()

@pytest.fixture
def sample_product(db_session):
    """Create a sample product for testing."""
    product = Product(
        sku="TEST-001",
        name="Test Product",
        category="Test",
        current_stock=100,
        lead_time_days=7,
        unit_cost=5.0
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product

@pytest.fixture
def sample_sales(db_session, sample_product):
    """Create sample sales data for testing."""
    from datetime import date, timedelta
    
    sales = []
    base_date = date(2025, 9, 1)
    
    for i in range(30):
        sale = Sale(
            product_id=sample_product.id,
            sale_date=base_date + timedelta(days=i),
            quantity=20 + (i % 5)  # Varying quantities 20-24
        )
        db_session.add(sale)
        sales.append(sale)
    
    db_session.commit()
    return sales
