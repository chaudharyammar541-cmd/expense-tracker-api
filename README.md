# Expense Tracker API

A REST API for tracking personal expenses, built with Python and FastAPI.

This is my flagship backend project. I am building it step by step:
first the API foundation, then a database, secure signup and login,
and finally expense management with a live deployment.

## Status

Day 4 complete: SQL database with User and Expense models, secure
signup and login (Argon2 password hashes, JWT token for 30 minutes),
and expense endpoints. A logged-in user can add an expense with
`POST /expenses` and list only their own with `GET /expenses` — the
owner always comes from the login token, never from the request.

## What is coming

- Get, update and delete your own expenses
- Filter by category and month, with a monthly summary
- Live deployment with public API docs

## How to run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/health — you should see `{"status": "ok"}`.
Interactive API docs are at http://127.0.0.1:8000/docs.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Tech

- Python
- FastAPI
- SQLAlchemy with SQLite (SQL database)
- Argon2 password hashing and JWT login
- Pytest

## Author

Ammar Nadeem — Software Engineering student at UMT Lahore,
aspiring Backend Developer.
