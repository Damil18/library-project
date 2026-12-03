"""E2E-тесты: сквозные сценарии через HTTP-клиент Flask."""

import pytest


@pytest.mark.e2e
def test_full_loan_flow(client):
    # 1. Добавляем книгу
    r1 = client.post("/books/", json={"isbn": "1", "title": "Test"})
    assert r1.status_code == 201

    # 2. Добавляем читателя
    r2 = client.post("/readers/", json={"name": "Ivan"})
    assert r2.status_code == 201
    reader_id = r2.get_json()["id"]

    # 3. Оформляем выдачу
    r3 = client.post("/loans/", json={"reader_id": reader_id, "isbn": "1"})
    assert r3.status_code == 201
    body = r3.get_json()
    assert "loan_id" in body and "due_date" in body


@pytest.mark.e2e
def test_loan_unknown_book_returns_404(client):
    r = client.post("/readers/", json={"name": "Ivan"})
    reader_id = r.get_json()["id"]
    resp = client.post("/loans/", json={"reader_id": reader_id, "isbn": "999"})
    assert resp.status_code == 404