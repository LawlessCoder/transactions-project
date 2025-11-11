# transactions/schemas.py
from pydantic import BaseModel
from typing import List, Optional
from uuid import uuid4
from transactions.schemas import TransactionSchema

class TransactionSummaryResponse(BaseModel):
    transactions: List[TransactionSchema]
    total_transactions: int
    total_amount: float
