import hashlib

def compute_tx_hash(tx, statement_header: str):
    """
    Generate a deterministic SHA-256 hash for a transaction.

    tx: object or dict with attributes/keys:
        - date (datetime.date or string)
        - description (str)
        - amount (float or string)
        - source (str or None)
    statement_header: header line from statement pdf
    """
    # Normalize date to YYYY-MM-DD
    if hasattr(tx, "date"):
        date_str = tx.date.isoformat() if hasattr(tx.date, "isoformat") else str(tx.date)
    else:
        date_str = str(tx["date"])

    # Normalize description: strip spaces, lowercase
    description = (tx.description.strip().lower() if hasattr(tx, "description") else tx["description"].strip().lower())

    # Normalize amount: float with 2 decimal places
    amount = float(tx.amount if hasattr(tx, "amount") else tx["amount"])
    amount_str = f"{amount:.2f}"

    # Normalize source: strip, lowercase, empty string if None
    source = (tx.source or "" if hasattr(tx, "source") else tx.get("source") or "").strip().lower()

    # Build the string and hash it
    s = f"{statement_header}-{date_str}-{description}-{amount_str}-{source}"
    return hashlib.sha256(s.encode("utf-8")).hexdigest()
