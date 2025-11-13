from pydantic import BaseModel
from typing import List, Optional, Type
from transactions.schemas import TransactionSchema

class StatementResult(BaseModel):
    bank: str = None
    transactions: List[TransactionSchema] = []
    total_transactions: int = 0
    total_amount: float = 0.0
    error: Optional[Type[Exception]] = None
