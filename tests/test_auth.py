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


def test_signup_rejects_duplicate_email_with_different_case(client):
    signup(client, email="Ammar@Example.com")
    response = signup(client, email="ammar@example.com")
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_email_is_saved_lowercase_and_login_ignores_case(client):
    created = signup(client, email="Ammar@Example.com")
    assert created.json()["email"] == "ammar@example.com"
    login = client.post(
        "/auth/login",
        data={"username": "AMMAR@EXAMPLE.COM", "password": "strong-password"},
    )
    assert login.status_code == 200


def test_login_unknown_email_looks_like_wrong_password(client):
    # Same message either way, so nobody can guess which emails exist.
    signup(client)
    wrong_password = client.post(
        "/auth/login",
        data={"username": "ammar@example.com", "password": "wrong-password"},
    )
    unknown_email = client.post(
        "/auth/login",
        data={"username": "nobody@example.com", "password": "strong-password"},
    )
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()
    assert wrong_password.headers["WWW-Authenticate"] == "Bearer"


def test_signup_rejects_bad_email_and_short_password(client):
    bad_email = signup(client, email="not-an-email")
    short_password = signup(client, password="short")
    assert bad_email.status_code == 422
    assert bad_email.json()["errors"][0]["field"] == "email"
    assert short_password.status_code == 422
    assert short_password.json()["errors"][0]["field"] == "password"


def test_expired_token_is_rejected(client, monkeypatch):
    from app import security

    user_id = signup(client).json()["id"]
    monkeypatch.setattr(security, "ACCESS_TOKEN_MINUTES", -1)
    expired = security.create_access_token(str(user_id))
    response = client.get(
        "/auth/me", headers={"Authorization": f"Bearer {expired}"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
