import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import tempfile
import os

from src.app import app
from src.models.base import Base
from src.extensions import get_db_session

test_db_session_local = None

def override_get_db():
    print(f"test_db_session_local: {test_db_session_local}")
    try:
        db = test_db_session_local()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db_session] = override_get_db

@pytest.fixture(scope="function", autouse=True)
def setup_and_teardown():
    global test_db_session_local
    # Create temporary SQLite file for tests
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    temp_db.close()
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{temp_db.name}"
    
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    test_db_session_local = TestingSessionLocal
    # Update the override
    app.dependency_overrides[get_db_session] = override_get_db
    # Drop tables if they exist
    Base.metadata.drop_all(bind=engine)
    # Create tables
    Base.metadata.create_all(bind=engine)
    print(f"Created DB: {SQLALCHEMY_DATABASE_URL}")
    yield
    # Drop tables
    Base.metadata.drop_all(bind=engine)
    # Clean up temp file
    os.unlink(temp_db.name)

@pytest.fixture(scope="session")
def test_app():
    return app

@pytest.fixture(scope="function")
def db_session():
    db = test_db_session_local()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture(scope="function")
def client(test_app):
    from fastapi.testclient import TestClient
    return TestClient(test_app)