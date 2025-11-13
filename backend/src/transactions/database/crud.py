# transactions/db/crud.py
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from transactions.database import TransactionModel
from transactions.schemas import TransactionSchema
from transactions.utils.hashing import compute_tx_hash

def create_transaction(db: Session, tx: TransactionSchema, statement_id: str) -> bool:
    """
    Insert transaction if not a duplicate based on hash.
    Returns True if inserted, False if skipped.
    """
    tx_hash = compute_tx_hash(tx, statement_id)

    db_tx = TransactionModel(
        tx_hash=tx_hash,
        date=tx.date,
        description=tx.description.strip(),
        amount=tx.amount,
        category=tx.category.value if hasattr(tx, "category") else None,
        source=tx.source if hasattr(tx, "source") else None
    )

    existing = db.query(TransactionModel).filter(TransactionModel.tx_hash == db_tx.tx_hash).first()
    if existing:
        return False
    try:
        db.add(db_tx)
        db.commit()
        return True
    except IntegrityError as e:
        db.rollback()  # hash already exists, skip duplicate
        print(f"IntegrityError inserting {tx.description}: {e}")
        return False
