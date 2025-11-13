from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List
from transactions.processors import StatementProcessor
from transactions.database import TransactionModel, get_db, crud
from transactions.schemas import StatementResult, BatchResult, TransactionSchema
from transactions.utils.hashing import compute_tx_hash

router = APIRouter(prefix="/statements", tags=["Statements"])

@router.post("/upload", response_model=BatchResult)
async def upload(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    processor = StatementProcessor()

    total_transactions_found = 0
    total_inserted = 0
    total_duplicates = 0
    total_failed = 0
    total_amount = 0.0
    errors: List[str] = []

    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            continue

        statement_id = file.filename  # or generate a UUID
        try:
            content = await file.read()
        except Exception as e:
            total_failed += 1
            errors.append(f"{file.filename} read/parse error: {e}")
        else:   
            statement_result = processor.process(content)
            if statement_result.error is not None:
                total_failed += 1
                errors.append(statement_result.error)
                continue
            
            total_transactions_found += statement_result.total_transactions

            for tx in statement_result.transactions:
                tx_hash = compute_tx_hash(tx, statement_id)
                print(f"Computed hash for {tx.description}: {tx_hash}")
                try:
                    # Attempt insertion with hash-based deduplication
                    inserted = crud.create_transaction(db, tx, statement_id)
                    if inserted:
                        print(f"Inserted={tx}")
                        total_inserted += 1
                        total_amount += tx.amount
                    else:
                        total_duplicates += 1

                except IntegrityError:
                    db.rollback()
                    total_duplicates += 1

                except Exception as e:
                    db.rollback()
                    total_failed += 1
                    errors.append(f"{file.filename} transaction error: {e}")

    db.commit()  # final commit after processing all files

    return BatchResult(
        num_statements_received=len(files),
        num_statements_failed=total_failed,
        num_transactions_inserted=total_inserted,
        num_duplicates_skipped=total_duplicates,
        total_amount_inserted=round(total_amount, 2),
        errors=errors,
        message=f"Transactions requested: {total_transactions_found}. Transactions inserted: {total_inserted}. Duplicate transactions: {total_duplicates}. Number of failures: {total_failed}."
    )

@router.get("/transactions", response_model=List[TransactionSchema])
def list_transactions(db: Session = Depends(get_db)):
    return db.query(TransactionModel).all()
