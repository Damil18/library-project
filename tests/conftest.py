"""Общие фикстуры для всех типов тестов."""

import sqlite3

import pytest

import app as app_module
from app import app as flask_app, init_db


@pytest.fixture
def db(tmp_path):
    """In-memory SQLite для интеграционных тестов."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    init_db(conn)
    yield conn
    conn.close()


@pytest.fixture
def client(tmp_path):
    """Flask test client для E2E-тестов на изолированной временной БД."""
    app_module.DATABASE = str(tmp_path / "test.db")
    flask_app.config["TESTING"] = True

    conn = sqlite3.connect(app_module.DATABASE)
    conn.row_factory = sqlite3.Row
    init_db(conn)
    conn.close()

    with flask_app.test_client() as c:
        yield c