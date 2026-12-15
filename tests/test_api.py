
import os
import pytest

os.environ["LIBRARY_DB"] = "test_library.db"

import app as library_app
import loans

KEY = {"X-API-Key": "kalvi-dev-key"}


@pytest.fixture
def client():
    if os.path.exists("test_library.db"):
        os.remove("test_library.db")

    library_app.init_db()
    return library_app.app.test_client()


# Loan rule tests

def test_due_date():
    assert loans.due_date("2026-12-06") == "2026-12-20"


def test_calculate_fine():
    assert loans.calculate_fine("2026-11-03", "2026-11-08") == 10


def test_can_borrow():
    assert loans.can_borrow(2) is True
    assert loans.can_borrow(3) is False


def test_is_overdue():
    assert loans.is_overdue("2026-11-24", None, "2026-12-06") is True
    assert loans.is_overdue("2026-12-06", None, "2026-12-06") is False


def test_fine_maximum_limit():
    assert loans.calculate_fine("2026-10-01", "2026-11-25") == 100


def test_member_summary():
    sample_loans = [
        {"due_on": "2026-11-24", "returned_on": None, "fine": 0},
        {"due_on": "2026-12-10", "returned_on": None, "fine": 0},
        {"due_on": "2026-11-20", "returned_on": "2026-11-25", "fine": 10}
    ]

    result = loans.member_summary(sample_loans, "2026-12-06")

    assert result["active_loans"] == 2
    assert result["overdue_loans"] == 1
    assert result["total_fine"] == 10


# API tests

def test_health_api(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_get_books(client):
    response = client.get("/books")
    assert response.status_code == 200
    assert response.get_json()["count"] == 10


def test_get_book_not_found(client):
    response = client.get("/books/999")
    assert response.status_code == 404


def test_borrow_book(client):
    response = client.post(
        "/loans",
        json={"book_id": 6, "member_id": 4, "borrowed_on": "2026-12-06"},
        headers=KEY
    )

    assert response.status_code == 201
    assert response.get_json()["due_on"] == "2026-12-20"


def test_borrow_unavailable_book(client):
    response = client.post(
        "/loans",
        json={"book_id": 7, "member_id": 4, "borrowed_on": "2026-12-06"},
        headers=KEY
    )

    assert response.status_code == 409
    assert response.get_json()["error"] == "No copies available"


def test_borrow_without_api_key(client):
    response = client.post(
        "/loans",
        json={"book_id": 6, "member_id": 4}
    )

    assert response.status_code == 401


def test_return_book(client):
    response = client.post(
        "/loans/5/return",
        json={"returned_on": "2026-12-06"},
        headers=KEY
    )

    assert response.status_code == 200
    assert response.get_json()["fine"] == 34


def test_return_book_twice(client):
    client.post(
        "/loans/5/return",
        json={"returned_on": "2026-12-06"},
        headers=KEY
    )

    response = client.post(
        "/loans/5/return",
        json={"returned_on": "2026-12-06"},
        headers=KEY
    )

    assert response.status_code == 409


def test_member_summary_api(client):
    response = client.get("/members/2/summary?today=2026-12-06")

    assert response.status_code == 200

    data = response.get_json()

    assert data["member_id"] == 2
    assert data["active_loans"] == 1
    assert data["overdue_loans"] == 1
    assert data["total_fine"] == 10
