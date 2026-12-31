from flask import Blueprint, jsonify, request

from app.constants.transactions import FIELDNAMES
from app.services import transactions as transaction_service

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.get("")
def list_transactions():
    """GET /api/transactions — return all transactions as JSON."""
    return jsonify(transaction_service.get_all())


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

    try:
        row = transaction_service.create(data)
    except Exception:
        return jsonify({"error": "Failed to create transaction"}), 500

    return jsonify(row), 201
