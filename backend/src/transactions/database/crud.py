# transactions/db/crud.py
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from transactions.database import TransactionModel
from transactions.schemas import TransactionSchema
from transactions.utils.hashing import compute_tx_hash

def create_transaction(db: Session, tx: TransactionSchema) -> bool:
    """
    Converts Pydantic Transaction to TransactionModel and inserts if not duplicate.
    Returns True if inserted, False if duplicate.
    """
    from transactions.database import TransactionModel

    tx_model = TransactionModel(
        tx_hash=tx.tx_hash,
        date=tx.date,
        description=tx.description,
        amount=tx.amount,
        category=tx.category,
    )

    try:
        db.add(tx_model)
        db.commit()
        return True
    except IntegrityError:
        db.rollback()
        return False