import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app
from src.database import Base, get_db
from src.config import Settings

TEST_DATABASE_URL = "postgresql://postgres:123321@localhost:5432/test_db"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

client = TestClient(app)

def test_successful_registration(setup_database):
    response = client.post("/api/register", json={
        "login": "testuser",
        "password": "StrongPass123!"
    })
    assert response.status_code == 201
    assert "id" in response.json()
    assert response.json()["login"] == "testuser"

def test_duplicate_login(setup_database):
    client.post("/api/register", json={
        "login": "duplicate",
        "password": "StrongPass123!"
    })
    
    response = client.post("/api/register", json={
        "login": "duplicate",
        "password": "AnotherPass123!"
    })
    
    assert response.status_code == 409
    assert "уже существует" in response.json()["detail"]

def test_weak_password(setup_database):
    response = client.post("/api/register", json={
        "login": "weakpass",
        "password": "weak"
    })
    
    assert response.status_code == 422
    assert "Пароль должен быть" in response.json()["detail"]