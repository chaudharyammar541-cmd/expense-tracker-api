from app.database import normalize_database_url


def test_neon_style_url_gets_psycopg_driver():
    url = "postgresql://user:pass@host/db?sslmode=require"
    assert normalize_database_url(url) == (
        "postgresql+psycopg://user:pass@host/db?sslmode=require"
    )


def test_old_postgres_scheme_gets_psycopg_driver():
    assert normalize_database_url("postgres://user:pass@host/db").startswith(
        "postgresql+psycopg://"
    )


def test_sqlite_url_is_left_alone():
    assert normalize_database_url("sqlite:///./expenses.db") == "sqlite:///./expenses.db"
