from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List
from transactions.processors import StatementProcessor
from transactions.database import TransactionModel, get_db, crud
from transactions.schemas import BatchResult, TransactionSchema

router = APIRouter(prefix="/statements", tags=["Statements"])
processor = StatementProcessor()

@router.post("/upload", response_model=BatchResult)
async def upload(files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    total_transactions_found = 0
    total_inserted = 0
    total_duplicates = 0
    total_failed = 0
    total_amount = 0.0
    errors: List[str] = []

    all_transactions = []

    # 1. Parse all files and collect transactions
    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            continue

        try:
            await file.seek(0)
            content = await file.read()
        except Exception as e:
            total_failed += 1
            errors.append(f"{file.filename} read/parse error: {e}")
            continue

        statement_result = processor.process(content)
        if statement_result.error is not None:
            total_failed += 1
            errors.append(statement_result.error)
            continue

        total_transactions_found += statement_result.total_transactions
        all_transactions.extend(statement_result.transactions)

    # 3. Fetch existing hashes to skip duplicates
    existing_hashes = {h[0] for h in db.query(TransactionModel.tx_hash).all()}

    # 4. Insert new transactions
    for tx in all_transactions:
        if tx.tx_hash in existing_hashes:
            total_duplicates += 1
            continue
 
        inserted = crud.create_transaction(db, tx)
        if inserted:
            total_inserted += 1
            total_amount += tx.amount
            existing_hashes.add(tx.tx_hash)  # prevent duplicates within this batch
        else:
            total_duplicates += 1

    # 5. Commit all at once
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        errors.append(f"Commit IntegrityError: {e}")
        total_failed += total_inserted
        total_inserted = 0

    return BatchResult(
        num_statements_received=len(files),
        num_statements_failed=total_failed,
        num_transactions_inserted=total_inserted,
        num_duplicates_skipped=total_duplicates,
        total_amount_inserted=round(total_amount, 2),
        errors=errors,
        message=f"Transactions requested: {total_transactions_found}. "
                f"Transactions inserted: {total_inserted}. "
                f"Duplicate transactions: {total_duplicates}. "
                f"Number of failures: {total_failed}."
    )


@router.get("/transactions", response_model=List[TransactionSchema])
def list_transactions(db: Session = Depends(get_db)):
    return db.query(TransactionModel).all()
