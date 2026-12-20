import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def signup(client, email="ammar@example.com", password="strong-password"):
    return client.post("/auth/signup", json={"email": email, "password": password})


def test_signup_creates_user_without_returning_password(client):
    response = signup(client)
    assert response.status_code == 201
    assert response.json()["email"] == "ammar@example.com"
    assert "password" not in response.json()
    assert "hashed_password" not in response.json()


def test_signup_rejects_duplicate_email(client):
    signup(client)
    assert signup(client).status_code == 400


def test_login_with_wrong_password_is_rejected(client):
    signup(client)
    response = client.post(
        "/auth/login",
        data={"username": "ammar@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_login_token_opens_me(client):
    signup(client)
    login = client.post(
        "/auth/login",
        data={"username": "ammar@example.com", "password": "strong-password"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "ammar@example.com"


def test_me_without_token_is_rejected(client):
    assert client.get("/auth/me").status_code == 401
