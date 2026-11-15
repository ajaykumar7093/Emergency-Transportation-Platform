import sys
import os
from datetime import datetime, timezone

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base, get_db
from app.core.config import settings
from app.utils.seed import seed_database
from app.main import app

# Use isolated SQLite database for unit and integration testing
TEST_DATABASE_URL = "sqlite:///./test_emergency.db"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_token(client):
    res = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "admin@emergency.org", "password": "Admin@123"}
    )
    return res.json()["access_token"]


@pytest.fixture
def dispatcher_token(client):
    res = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "dispatcher@emergency.org", "password": "Dispatcher@123"}
    )
    return res.json()["access_token"]


@pytest.fixture
def user_token(client):
    res = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "user@emergency.org", "password": "User@123"}
    )
    return res.json()["access_token"]


@pytest.fixture
def driver_token(client):
    res = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"email": "driver1@emergency.org", "password": "Driver@123"}
    )
    return res.json()["access_token"]
