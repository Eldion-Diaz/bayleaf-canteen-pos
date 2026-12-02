"""Text-file receipt log kept separate from Django views."""
from pathlib import Path

DEFAULT_LOG_PATH = Path(__file__).resolve().parent.parent / "data" / "receipt_log.txt"


def initialize_receipt_log(path=DEFAULT_LOG_PATH):
    """Create or reset the receipt log file with a header using write ('w') mode."""
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, mode="w", encoding="utf-8") as handle:
            handle.write("REFERENCE | CREATED_AT | CASHIER | ORDER_TYPE | TOTAL_PHP | CASH_PHP | CHANGE_PHP\n")
        return {"ok": True, "path": str(path)}
    except PermissionError:
        return {"ok": False, "error": f"Permission denied while writing to {path}."}


def append_receipt_record(transaction, path=DEFAULT_LOG_PATH):
    """Append one completed transaction line using append ('a') mode."""
    path = Path(path)
    line = (
        f"{transaction['id']} | {transaction['createdAt']} | {transaction['cashier']} | "
        f"{transaction['orderType']} | {transaction['total'] / 100:.2f} | "
        f"{transaction['cash'] / 100:.2f} | {transaction['change'] / 100:.2f}\n"
    )
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, mode="a", encoding="utf-8") as handle:
            handle.write(line)
        return {"ok": True}
    except PermissionError:
        return {"ok": False, "warning": f"Receipt saved in database, but could not append to {path}."}


def read_receipt_records(path=DEFAULT_LOG_PATH):
    """Read all stored receipt lines using read ('r') mode."""
    path = Path(path)
    try:
        with open(path, mode="r", encoding="utf-8") as handle:
            lines = [row.rstrip("\n") for row in handle if row.strip()]
        return {"ok": True, "records": lines}
    except FileNotFoundError:
        return {"ok": False, "records": [], "warning": "Receipt log file not found yet. No file records to display."}
    except PermissionError:
        return {"ok": False, "records": [], "warning": f"Permission denied when reading {path}."}