import hashlib

def normalize_transaction(tx, statement_header: str):
    """
    Normalize fields before hashing:
    - Strip leading/trailing whitespace
    - Collapse multiple spaces to one
    - Remove invisible characters if needed
    - Uppercase for consistent matching
    """
    import unicodedata

    description = tx.description.strip()
    description = " ".join(description.split())      # collapse spaces
    description = unicodedata.normalize("NFKC", description)
    description = description.upper()                # normalize casing

    date_str = tx.date.isoformat()                  # make date consistent
    
    amount_str = f"{tx.amount:.2f}"                # consistent formatting

    # Normalize source: strip, lowercase, empty string if None
    source = (tx.source or "" if hasattr(tx, "source") else tx.get("source") or "").strip().lower()

    # 🔥 ADD DEBUG HERE
    print("\n=== NORMALIZATION DEBUG ===")
    print("DESCRIPTION:", repr(description))
    print("DATE:", repr(date_str))
    print("AMOUNT:", repr(amount_str))
    print("SOURCE:", repr(source))
    print("HEADER:", repr(statement_header.group(0)))

    combined = f"{statement_header.group(0)}-{date_str}-{description}-{amount_str}-{source}"
    print("COMBINED STRING:", repr(combined))  # final before hashing
    print("=== END DEBUG ===\n")

    return combined 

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

    # Build the string and hash it
    s = normalize_transaction(tx, statement_header)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()
