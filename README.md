# Expense Tracker API

A REST API for tracking personal expenses, built with Python and FastAPI.

**Live API:** https://expense-tracker-api-ammar-8d93.vercel.app
**Interactive docs:** https://expense-tracker-api-ammar-8d93.vercel.app/docs

This is my flagship backend project, built step by step over nine days:
API foundation, database, secure signup and login, expense management,
tests, and a live deployment.

## Status

Complete and deployed live: SQL database with User and Expense models, secure
signup and login (Argon2 password hashes, JWT token for 30 minutes),
and full expense management. A logged-in user can add an expense with
`POST /expenses`, list only their own with `GET /expenses`, and get,
update or delete one of their own with `GET`, `PATCH` and `DELETE`
on `/expenses/{id}`. The list can be filtered by category and month,
for example `GET /expenses?category=Food&month=2026-12`, and
`GET /expenses/summary?month=2026-12` returns that month's total,
expense count and totals by category. The owner always comes from the
login token, never from the request, and another user's expense
answers 404 — the same as one that does not exist. Wrong input gets a
clear error instead of a crash or a silent save: blank titles and
categories, empty updates, null required fields, unknown fields and
impossible months are rejected with 422, and titles, categories and
notes are trimmed.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/health` | Check the API is running |
| POST | `/auth/signup` | Create an account |
| POST | `/auth/login` | Log in and get a token |
| GET | `/auth/me` | See the logged-in user |
| POST | `/expenses` | Add an expense |
| GET | `/expenses` | List my expenses, filter by category/month |
| GET | `/expenses/summary` | Monthly total and totals by category |
| GET | `/expenses/{id}` | Get one of my expenses |
| PATCH | `/expenses/{id}` | Update part of an expense |
| DELETE | `/expenses/{id}` | Delete an expense |

## Errors

Wrong input answers 422 and names the field that is wrong:

```json
{
  "detail": "Please check your input",
  "errors": [{"field": "title", "message": "Field required"}]
}
```

Login and token problems answer 401 with a plain `detail` message,
and a missing expense (or another user's expense) answers 404.

## What I learned

- Designing REST endpoints and clear error responses
- SQLAlchemy models and relationships (a user owns many expenses)
- Password hashing with Argon2 and JWT login tokens
- Ownership checks, so users only ever see their own data
- Writing tests first for the behaviour that matters (44 tests)
- Deploying from GitHub to a live host with a real Postgres database,
  keeping secrets in environment values, never in code

## How to run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/health — you should see `{"status": "ok"}`.
Interactive API docs are at http://127.0.0.1:8000/docs.

## Example

After signup and login, add an expense with your token:

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Bus fare", "amount": 100, "category": "transport"}'
```

See a month's summary:

```bash
curl "http://127.0.0.1:8000/expenses/summary?month=2026-12" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Deployment

The API deploys from GitHub to Vercel (`api/index.py` + `vercel.json`),
with the database on Neon Postgres so data survives restarts.
Two environment values are set on the host, never in code:
`DATABASE_URL` (from Neon) and `SECRET_KEY` (a long random value).
`render.yaml` is also included as an alternative host config.
Every push to `main` deploys automatically.

## Tech

- Python
- FastAPI
- SQLAlchemy — SQLite locally, Postgres (Neon) when deployed
- Argon2 password hashing and JWT login
- Pytest (44 tests)

## Author

Ammar Nadeem — Software Engineering student at UMT Lahore,
aspiring Backend Developer.

- GitHub: https://github.com/chaudharyammar541-cmd
- LinkedIn: https://www.linkedin.com/in/ammar-nadeem-774a4a3b9
- Portfolio: https://ammar-nadeem-portfolio.netlify.app/
