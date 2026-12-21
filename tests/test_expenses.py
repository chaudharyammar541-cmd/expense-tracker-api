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


def auth_headers(client, email):
    client.post("/auth/signup", json={"email": email, "password": "strong-password"})
    login = client.post(
        "/auth/login", data={"username": email, "password": "strong-password"}
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_create_and_list_my_expense(client):
    headers = auth_headers(client, "ammar@example.com")
    created = client.post(
        "/expenses",
        json={"title": "Bus fare", "amount": 150, "category": "Transport"},
        headers=headers,
    )
    assert created.status_code == 201
    assert created.json()["title"] == "Bus fare"
    assert created.json()["date"]  # defaults to today when not sent

    listed = client.get("/expenses", headers=headers)
    assert listed.status_code == 200
    assert [item["title"] for item in listed.json()] == ["Bus fare"]


def test_expenses_need_login(client):
    assert client.get("/expenses").status_code == 401
    response = client.post(
        "/expenses", json={"title": "Tea", "amount": 100, "category": "Food"}
    )
    assert response.status_code == 401


def test_user_only_sees_own_expenses(client):
    first = auth_headers(client, "first@example.com")
    second = auth_headers(client, "second@example.com")
    client.post(
        "/expenses",
        json={"title": "First user lunch", "amount": 500, "category": "Food"},
        headers=first,
    )

    assert client.get("/expenses", headers=second).json() == []
    titles = [item["title"] for item in client.get("/expenses", headers=first).json()]
    assert titles == ["First user lunch"]


def test_amount_must_be_positive(client):
    headers = auth_headers(client, "ammar@example.com")
    response = client.post(
        "/expenses",
        json={"title": "Free thing", "amount": 0, "category": "Food"},
        headers=headers,
    )
    assert response.status_code == 422
