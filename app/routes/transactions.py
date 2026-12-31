import csv
import os
import random
from pathlib import Path

from flask import Blueprint, jsonify, request

transactions_bp = Blueprint("transactions", __name__)

CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "transactions.csv"

FIELDNAMES = [
    "Transaction Date",
    "Account Number",
    "Account Holder Name",
    "Amount",
    "Status",
]

STATUSES = ["Pending", "Settled", "Failed"]


def _read_csv() -> list[dict]:
    if not CSV_PATH.exists():
        return []
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _append_csv(row: dict) -> None:
    write_header = not CSV_PATH.exists() or CSV_PATH.stat().st_size == 0
    with CSV_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if write_header:
            writer.writeheader()
        writer.writerow(row)


@transactions_bp.get("")
def list_transactions():
    """GET /api/transactions — return all transactions as JSON."""
    return jsonify(_read_csv())


@transactions_bp.post("")
def create_transaction():
    """POST /api/transactions — append a new transaction to the CSV.

    Expected JSON body:
        {
            "Transaction Date": "YYYY-MM-DD",
            "Account Number": "XXXX-XXXX-XXXX",
            "Account Holder Name": "Full Name",
            "Amount": "123.45"
        }

    Status is assigned randomly by the server.
    """
    data = request.get_json(force=True)

    missing = [f for f in FIELDNAMES if f != "Status" and f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    row = {
        "Transaction Date": data["Transaction Date"],
        "Account Number": data["Account Number"],
        "Account Holder Name": data["Account Holder Name"],
        "Amount": data["Amount"],
        "Status": random.choice(STATUSES),
    }

    _append_csv(row)
    return jsonify(row), 201
