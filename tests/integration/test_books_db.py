"""Integration-тесты: работа с реальной (in-memory) SQLite."""

import pytest


@pytest.mark.integration
def test_save_book(db):
    db.execute("INSERT INTO books (isbn, title) VALUES ('1', 'Test')")
    db.commit()
    row = db.execute("SELECT * FROM books WHERE isbn = '1'").fetchone()
    assert row["title"] == "Test"


@pytest.mark.integration
def test_unique_isbn_violation(db):
    db.execute("INSERT INTO books (isbn, title) VALUES ('1', 'A')")
    db.commit()
    with pytest.raises(Exception):
        db.execute("INSERT INTO books (isbn, title) VALUES ('1', 'B')")
        db.commit()


@pytest.mark.integration
def test_insert_reader(db):
    cur = db.execute("INSERT INTO readers (name) VALUES ('Ivan')")
    db.commit()
    row = db.execute("SELECT name FROM readers WHERE id = ?",
                     (cur.lastrowid,)).fetchone()
    assert row["name"] == "Ivan"
