# Transaction Management System — Backend

A Python/Flask REST API that manages financial transactions stored in a CSV file.

---

## Prerequisites

- Python 3.12 or higher

Check your version:
```bash
python --version
```

---

## Installation

From the `backend/` directory:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

The first command creates a local virtual environment so dependencies are isolated from the rest of your system. You need to activate it (`source venv/bin/activate`) every time you open a new terminal session before running the app.

---

## Running the Application

```bash
source venv/bin/activate
python run.py
```

The server starts at **http://localhost:5000**.

---

## API Documentation

### Health Check

**GET** `/api/health`

Confirms the server is running.

**Response `200`**
```json
{ "status": "ok" }
```

---

### Get All Transactions

**GET** `/api/transactions`

Returns all transactions sorted by date, oldest first.

**Response `200`**
```json
[
  {
    "Transaction Date": "2025-01-15",
    "Account Number": "1111-2222-3333",
    "Account Holder Name": "Jane Doe",
    "Amount": "99.99",
    "Status": "Settled"
  }
]
```

---

### Create a Transaction

**POST** `/api/transactions`

Creates a new transaction. The server randomly assigns a `Status` — you do not provide it.

**Request body**
```json
{
  "Transaction Date": "2025-03-11",
  "Account Number": "1111-2222-3333",
  "Account Holder Name": "Jane Doe",
  "Amount": "99.99"
}
```

All four fields are required.

**Response `201`**
```json
{
  "Transaction Date": "2025-03-11",
  "Account Number": "1111-2222-3333",
  "Account Holder Name": "Jane Doe",
  "Amount": "99.99",
  "Status": "Settled"
}
```

**Error responses**

| Status | Body | Cause |
|--------|------|-------|
| `400` | `{"error": "Missing fields: <field list>"}` | One or more required fields are absent from the request body |
| `500` | `{"error": "Failed to create transaction"}` | Server-side error while writing the transaction |

---

## Testing

### Run the tests

```bash
source venv/bin/activate
python -m pytest tests/ -v
```

Each test uses a temporary CSV file so the real `data/transactions.csv` is never touched.

### What each test covers

| Test | What it checks |
|------|----------------|
| `test_health` | `GET /api/health` returns `200` and `{"status": "ok"}` |
| `test_get_transactions_empty` | `GET /api/transactions` returns an empty list when the CSV is empty |
| `test_get_transactions_sorted` | `GET /api/transactions` returns rows sorted by `Transaction Date` ascending, even when the CSV is written out of order |
| `test_create_transaction_success` | `POST /api/transactions` with a valid body returns `201`, echoes all submitted fields, and sets `Status` to one of the three valid values |
| `test_create_transaction_missing_fields` | `POST /api/transactions` with one or more fields absent returns `400` with an `"error"` key naming the missing fields |
| `test_create_transaction_server_error` | `POST /api/transactions` returns `500` when the service layer raises an exception |

---

### Manual testing with curl

**Health check**
```bash
curl http://localhost:5000/api/health
```

**List all transactions**
```bash
curl http://localhost:5000/api/transactions
```

**Create a transaction**
```bash
curl -X POST http://localhost:5000/api/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "Transaction Date": "2025-06-01",
    "Account Number": "1234-5678-9012",
    "Account Holder Name": "Jane Doe",
    "Amount": "99.99"
  }'
```

**Missing fields (triggers 400)**
```bash
curl -X POST http://localhost:5000/api/transactions \
  -H "Content-Type: application/json" \
  -d '{"Amount": "50.00"}'
```

---

## Project Structure

```
backend/
├── .github/
│   └── workflows/
│       └── build.yml        # CI pipeline
├── app/
│   ├── __init__.py          # Flask app factory — sets up CORS and registers routes
│   ├── constants/
│   │   └── transactions.py  # Shared constants: CSV field names, valid status values
│   ├── routes/
│   │   └── transactions.py  # HTTP route handlers (request parsing, response formatting)
│   └── services/
│       └── transactions.py  # Business logic — reads from and writes to the CSV file
├── data/
│   └── transactions.csv     # Persistent data store (12 sample rows included)
├── venv/                    # Virtual environment — not committed to version control
├── requirements.txt         # Python dependencies
└── run.py                   # Entry point — starts the Flask development server
```

---

## AI Usage

This project was built with the assistance of [Kiro](https://kiro.dev), an AI coding assistant.

Kiro was used throughout the development process to:

- Scaffold the Flask project structure (app factory, blueprints, service/route separation)
- Write the CSV read/write logic and sorting in the service layer
- Set up CORS and route registration
- Write the pytest test suite, including fixtures that isolate tests from the real CSV
- Write and refine this README

All code was reviewed and approved at each step. Architectural decisions — such as separating constants, services, and routes into distinct layers — were made collaboratively, with Kiro providing options and trade-offs where relevant.
