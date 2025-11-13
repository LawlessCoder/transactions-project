from fastapi import APIRouter, UploadFile, File
from fastapi import Depends
from typing import List
from sqlalchemy.orm import Session
from transactions.database import get_db
from transactions.schemas import TransactionSchema
from transactions.database import TransactionModel
from transactions.processors import StatementProcessor
from transactions.schemas import StatementResult, BatchResult

router = APIRouter(prefix="/statements", tags=["Statements"])

@router.get("/transactions", response_model=List[TransactionSchema])
async def read_transactions(db: Session = Depends(get_db)):
    return db.query(TransactionModel).all()
