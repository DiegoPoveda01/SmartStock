import os
import tempfile
from pathlib import Path
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.core.database import Base
from backend.app.main import app
from backend.app.core.database import get_db
from httpx import AsyncClient, ASGITransport

TEST_DB_PATH = Path(__file__).parent / "test.db"

@pytest.fixture(scope="session", autouse=True)
def _set_envs():
    os.environ.setdefault("ENVIRONMENT", "test")
    os.environ.setdefault("MODEL_CACHE_DIR", str(Path(tempfile.gettempdir()) / "models_cache_test"))
    yield

@pytest.fixture(scope="session")
def engine():
    url = f"sqlite:///{TEST_DB_PATH}"
    eng = create_engine(url, connect_args={"check_same_thread": False}, future=True)
    Base.metadata.create_all(bind=eng)
    yield eng
    Base.metadata.drop_all(bind=eng)
    try:
        TEST_DB_PATH.unlink(missing_ok=True)
    except Exception:
        pass

@pytest.fixture()
def db_session(engine):
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture()
def client(db_session):
    # Override dependency to use test session
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app, lifespan="on")
    return AsyncClient(transport=transport, base_url="http://test")
