# Expense Tracker API

A REST API for tracking personal expenses, built with Python and FastAPI.

This is my flagship backend project. I am building it step by step:
first the API foundation, then a database, secure signup and login,
and finally expense management with a live deployment.

## Status

Day 3 complete: SQL database with User and Expense models, plus
signup and login. Passwords are saved only as Argon2 hashes, and
login returns a JWT token that expires after 30 minutes.

## What is coming

- Add, list, update and delete your own expenses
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
