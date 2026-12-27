"""
Pytest Configuration and Fixtures

Provides shared test fixtures for the Expense Tracker API.

Responsibilities:
- Configure an isolated test database.
- Create and manage test database sessions.
- Override FastAPI database dependencies.
- Provide a TestClient for API endpoint testing.
- Ensure test resources are properly cleaned up.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models
from app.db.base import Base
from app.db.session import get_db
from app.main import app

# Configure an in-memory SQLite test database.
TEST_DATABASE_URL = "sqlite://"
test_engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool
)

# Create a test database session factory.
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)


# Create database tables before each test and clean them up afterwards.
@pytest.fixture()
def test_db():
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)


# Provides a FastAPI TestClient using the isolated SQLite test database.
# Temporarily overrides get_db and restores previous overrides after testing.
# Ensures dependency configuration is restored even if a test fails.
@pytest.fixture()
def client(test_db):
    def override_get_db():
        yield test_db

    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides = previous_overrides


# Provides reusable sample registration data for endpoint tests.
@pytest.fixture()
def sample_user():
    return {
        "email": "roman@example.com",
        "phone_number": "9800000000",
        "password": "Roman@123",
    }
