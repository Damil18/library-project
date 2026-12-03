"""Минимальное Flask-приложение библиотеки."""

import sqlite3
from datetime import date

from flask import Flask, request, g

from books.service import calculate_fine, calculate_due_date

app = Flask(__name__)
DATABASE = "library.db"


def get_db() -> sqlite3.Connection:
    """Ленивое подключение к БД в контексте запроса."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    """Закрываем соединение по завершении запроса."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(conn: sqlite3.Connection) -> None:
    """Создаёт таблицы, если их нет."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS books (
            isbn  TEXT PRIMARY KEY,
            title TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS readers (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS loans (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            reader_id INTEGER NOT NULL,
            isbn      TEXT NOT NULL,
            due_date  TEXT NOT NULL
        );
    """)
    conn.commit()


@app.post("/books/")
def add_book():
    data = request.get_json()
    db = get_db()
    db.execute("INSERT INTO books (isbn, title) VALUES (?, ?)",
               (data["isbn"], data["title"]))
    db.commit()
    return {"status": "created"}, 201


@app.post("/readers/")
def add_reader():
    data = request.get_json()
    db = get_db()
    cur = db.execute("INSERT INTO readers (name) VALUES (?)", (data["name"],))
    db.commit()
    return {"id": cur.lastrowid}, 201


@app.post("/loans/")
def create_loan():
    data = request.get_json()
    db = get_db()

    book = db.execute("SELECT * FROM books WHERE isbn = ?", (data["isbn"],)).fetchone()
    reader = db.execute("SELECT * FROM readers WHERE id = ?", (data["reader_id"],)).fetchone()
    if not book or not reader:
        return {"error": "book or reader not found"}, 404

    due = calculate_due_date(date.today()).isoformat()
    cur = db.execute(
        "INSERT INTO loans (reader_id, isbn, due_date) VALUES (?, ?, ?)",
        (data["reader_id"], data["isbn"], due))
    db.commit()
    return {"loan_id": cur.lastrowid, "due_date": due}, 201


@app.get("/loans/<int:loan_id>/fine/")
def loan_fine(loan_id: int):
    db = get_db()
    loan = db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    if not loan:
        return {"error": "not found"}, 404

    due = date.fromisoformat(loan["due_date"])
    overdue_days = max(0, (date.today() - due).days)
    return {"fine": calculate_fine(overdue_days)}


if __name__ == "__main__":
    conn = sqlite3.connect(DATABASE)
    init_db(conn)
    conn.close()
    app.run(debug=True)