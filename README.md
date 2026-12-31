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
