import csv
from datetime import date
import random
from pathlib import Path

from app.constants.transactions import FIELDNAMES, STATUSES

CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "transactions.csv"


def get_all() -> list[dict]:
    if not CSV_PATH.exists():
        return []
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return sorted(rows, key=lambda r: date.fromisoformat(r["Transaction Date"]))


def create(data: dict) -> dict:
    row = {
        "Transaction Date": data["Transaction Date"],
        "Account Number": data["Account Number"],
        "Account Holder Name": data["Account Holder Name"],
        "Amount": data["Amount"],
        "Status": random.choice(STATUSES),
    }
    _append_csv(row)
    return row


def _append_csv(row: dict) -> None:
    write_header = not CSV_PATH.exists() or CSV_PATH.stat().st_size == 0
    with CSV_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if write_header:
            writer.writeheader()
        writer.writerow(row)
