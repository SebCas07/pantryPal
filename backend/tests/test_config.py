from app.config import database_url


def clear(monkeypatch):
    for key in (
        "DATABASE_URL",
        "INSTANCE_CONNECTION_NAME",
        "DB_USER",
        "DB_NAME",
        "DB_PASS",
    ):
        monkeypatch.delenv(key, raising=False)


def test_full_database_url_wins(monkeypatch):
    clear(monkeypatch)
    full_url = "postgresql+psycopg2://user:password@localhost/pantry"
    monkeypatch.setenv("DATABASE_URL", full_url)
    monkeypatch.setenv("INSTANCE_CONNECTION_NAME", "project:region:instance")
    monkeypatch.setenv("DB_PASS", "secret")

    assert database_url() == full_url


def test_cloud_sql_url_is_built_from_secret_password(monkeypatch):
    clear(monkeypatch)
    monkeypatch.setenv("INSTANCE_CONNECTION_NAME", "project:region:instance")
    monkeypatch.setenv("DB_USER", "pantry-user")
    monkeypatch.setenv("DB_NAME", "pantry-db")
    monkeypatch.setenv("DB_PASS", "p@ss:/?#")

    assert database_url() == (
        "postgresql+psycopg2://pantry-user:p%40ss%3A%2F%3F%23@/"
        "pantry-db?host=/cloudsql/project:region:instance"
    )


def test_falls_back_to_local_sqlite(monkeypatch):
    clear(monkeypatch)

    assert database_url() == "sqlite:///pantrypal.db"
