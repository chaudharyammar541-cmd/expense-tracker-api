"""Wrong input should get a clear error, never a crash or a silent save."""


def auth_headers(client, email):
    client.post("/auth/signup", json={"email": email, "password": "strong-password"})
    login = client.post(
        "/auth/login", data={"username": email, "password": "strong-password"}
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def create_expense(client, headers, **extra):
    body = {"title": "Tea", "amount": 100, "category": "Food", **extra}
    return client.post("/expenses", json=body, headers=headers)


def test_whitespace_only_title_or_category_is_rejected(client):
    headers = auth_headers(client, "spaces@example.com")
    blank_title = create_expense(client, headers, title="   ")
    blank_category = create_expense(client, headers, category="   ")
    assert blank_title.status_code == 422
    assert blank_title.json()["errors"][0]["field"] == "title"
    assert blank_category.status_code == 422
    assert blank_category.json()["errors"][0]["field"] == "category"


def test_title_and_category_are_trimmed(client):
    headers = auth_headers(client, "trim@example.com")
    created = create_expense(client, headers, title="  Tea  ", category=" Food ")
    assert created.status_code == 201
    assert created.json()["title"] == "Tea"
    assert created.json()["category"] == "Food"


def test_note_is_trimmed_and_blank_note_means_no_note(client):
    headers = auth_headers(client, "note@example.com")
    with_note = create_expense(client, headers, note="  with friends  ")
    blank_note = create_expense(client, headers, note="   ")
    assert with_note.json()["note"] == "with friends"
    assert blank_note.json()["note"] is None


def test_empty_update_is_rejected(client):
    headers = auth_headers(client, "empty@example.com")
    created = create_expense(client, headers).json()
    response = client.patch(f"/expenses/{created['id']}", json={}, headers=headers)
    assert response.status_code == 422
    assert response.json()["detail"] == "Send at least one field to update"


def test_null_title_update_is_rejected_not_a_crash(client):
    headers = auth_headers(client, "null@example.com")
    created = create_expense(client, headers).json()
    response = client.patch(
        f"/expenses/{created['id']}", json={"title": None}, headers=headers
    )
    assert response.status_code == 422
    assert "title" in response.json()["detail"]
    saved = client.get(f"/expenses/{created['id']}", headers=headers).json()
    assert saved["title"] == "Tea"


def test_note_can_be_cleared_with_null(client):
    headers = auth_headers(client, "clear@example.com")
    created = create_expense(client, headers, note="with friends").json()
    response = client.patch(
        f"/expenses/{created['id']}", json={"note": None}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["note"] is None


def test_bad_token_is_rejected_with_clear_error(client):
    response = client.get(
        "/expenses", headers={"Authorization": "Bearer not-a-real-token"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_missing_field_error_names_the_field(client):
    headers = auth_headers(client, "missing@example.com")
    response = client.post(
        "/expenses", json={"amount": 100, "category": "Food"}, headers=headers
    )
    assert response.status_code == 422
    assert response.json()["detail"] == "Please check your input"
    assert response.json()["errors"] == [
        {"field": "title", "message": "Field required"}
    ]


def test_unknown_field_is_rejected(client):
    # Sending owner_id must fail loudly; the owner only comes from the token.
    headers = auth_headers(client, "extra@example.com")
    response = create_expense(client, headers, owner_id=999)
    assert response.status_code == 422
    assert response.json()["errors"][0]["field"] == "owner_id"


def test_bad_date_is_rejected(client):
    headers = auth_headers(client, "date@example.com")
    response = create_expense(client, headers, date="24-12-2026")
    assert response.status_code == 422
    assert response.json()["errors"][0]["field"] == "date"


def test_negative_amount_is_rejected(client):
    headers = auth_headers(client, "negative@example.com")
    assert create_expense(client, headers, amount=-50).status_code == 422


def test_summary_without_month_is_rejected(client):
    headers = auth_headers(client, "nomonth@example.com")
    response = client.get("/expenses/summary", headers=headers)
    assert response.status_code == 422
    assert response.json()["errors"][0]["field"] == "month"


def test_impossible_months_are_rejected_not_a_crash(client):
    headers = auth_headers(client, "years@example.com")
    for month in ("0000-01", "9999-12"):
        summary = client.get(
            "/expenses/summary", params={"month": month}, headers=headers
        )
        listing = client.get("/expenses", params={"month": month}, headers=headers)
        assert summary.status_code == 422
        assert listing.status_code == 422


def test_blank_category_filter_is_rejected(client):
    headers = auth_headers(client, "filter@example.com")
    response = client.get("/expenses", params={"category": "   "}, headers=headers)
    assert response.status_code == 422
    assert response.json()["detail"] == "Category filter cannot be blank"


def test_missing_expense_is_a_clear_404(client):
    headers = auth_headers(client, "missing-id@example.com")
    response = client.get("/expenses/9999", headers=headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Expense not found"


def test_non_number_expense_id_is_rejected(client):
    headers = auth_headers(client, "bad-id@example.com")
    response = client.get("/expenses/abc", headers=headers)
    assert response.status_code == 422
    assert response.json()["errors"][0]["field"] == "expense_id"
