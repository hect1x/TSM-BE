from flask import Blueprint, jsonify, request

transactions_bp = Blueprint("transactions", __name__)

# In-memory store — replace with a real DB layer later
_transactions: list[dict] = []
_next_id = 1


@transactions_bp.get("/")
def list_transactions():
    return jsonify(_transactions)


@transactions_bp.post("/")
def create_transaction():
    global _next_id
    data = request.get_json(force=True)
    transaction = {"id": _next_id, **data}
    _transactions.append(transaction)
    _next_id += 1
    return jsonify(transaction), 201


@transactions_bp.get("/<int:transaction_id>")
def get_transaction(transaction_id: int):
    match = next((t for t in _transactions if t["id"] == transaction_id), None)
    if match is None:
        return jsonify({"error": "Not found"}), 404
    return jsonify(match)


@transactions_bp.delete("/<int:transaction_id>")
def delete_transaction(transaction_id: int):
    global _transactions
    before = len(_transactions)
    _transactions = [t for t in _transactions if t["id"] != transaction_id]
    if len(_transactions) == before:
        return jsonify({"error": "Not found"}), 404
    return "", 204
