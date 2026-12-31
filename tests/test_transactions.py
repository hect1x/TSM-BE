import csv
import pytest

from app import create_app
from app.constants.transactions import FIELDNAMES, STATUSES
import app.services.transactions as transaction_service


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def temp_csv(tmp_path):
    """Return a Path to a fresh, empty CSV file inside pytest's tmp_path."""
    return tmp_path / "transactions.csv"


@pytest.fixture()
def client(temp_csv, monkeypatch):
    """Flask test client with CSV_PATH redirected to the temp file."""
    monkeypatch.setattr(transaction_service, "CSV_PATH", temp_csv)

    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as c:
        yield c


def _write_csv(path, rows):
    """Write rows (list of dicts) to path with the standard header."""
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_health(client):
    """GET /api/health returns 200 and {"status": "ok"}."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_get_transactions_empty(client):
    """GET /api/transactions with no CSV data returns an empty list."""
    response = client.get("/api/transactions")
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_transactions_sorted(client, temp_csv, monkeypatch):
    """GET /api/transactions returns rows sorted by Transaction Date ascending."""
    monkeypatch.setattr(transaction_service, "CSV_PATH", temp_csv)

    # Seed the CSV with rows deliberately out of order.
    seed_rows = [
        {
            "Transaction Date": "2025-03-10",
            "Account Number": "1111-2222-3333",
            "Account Holder Name": "Alice",
            "Amount": "100.00",
            "Status": "Settled",
        },
        {
            "Transaction Date": "2025-03-05",
            "Account Number": "4444-5555-6666",
            "Account Holder Name": "Bob",
            "Amount": "200.00",
            "Status": "Pending",
        },
        {
            "Transaction Date": "2025-03-07",
            "Account Number": "7777-8888-9999",
            "Account Holder Name": "Carol",
            "Amount": "300.00",
            "Status": "Failed",
        },
    ]
    _write_csv(temp_csv, seed_rows)

    response = client.get("/api/transactions")
    assert response.status_code == 200

    dates = [row["Transaction Date"] for row in response.get_json()]
    assert dates == sorted(dates), "Transactions are not sorted by date ascending"


def test_create_transaction_success(client):
    """POST /api/transactions with a valid body returns 201 and a complete row."""
    payload = {
        "Transaction Date": "2025-06-01",
        "Account Number": "1234-5678-9012",
        "Account Holder Name": "Jane Doe",
        "Amount": "99.99",
    }
    response = client.post("/api/transactions", json=payload)
    assert response.status_code == 201

    body = response.get_json()
    # All submitted fields must be echoed back.
    for key, value in payload.items():
        assert body[key] == value, f"Field '{key}' missing or wrong in response"

    # Server must assign a valid status.
    assert "Status" in body
    assert body["Status"] in STATUSES


def test_create_transaction_missing_fields(client):
    """POST /api/transactions without required fields returns 400."""
    # Send only one field — the other three are missing.
    response = client.post("/api/transactions", json={"Amount": "50.00"})
    assert response.status_code == 400

    body = response.get_json()
    assert "error" in body
    assert "Missing fields" in body["error"]


def test_create_transaction_server_error(client, monkeypatch):
    """POST /api/transactions returns 500 when the service layer raises."""
    def _boom(data):
        raise RuntimeError("disk full")

    monkeypatch.setattr(transaction_service, "create", _boom)

    payload = {
        "Transaction Date": "2025-06-01",
        "Account Number": "1234-5678-9012",
        "Account Holder Name": "Jane Doe",
        "Amount": "99.99",
    }
    response = client.post("/api/transactions", json=payload)
    assert response.status_code == 500
