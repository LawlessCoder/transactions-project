from pydantic import BaseModel
from typing import List
from transactions.schemas import TransactionSchema

class StatementResult(BaseModel):
    bank: str
    transactions: List[TransactionSchema]
    total_transactions: int
    total_amount: float
