from pydantic import BaseModel, Field
from typing import List, Optional, Type
from transactions.schemas import TransactionSchema

class StatementResult(BaseModel):
    bank: str = None
    transactions: List[TransactionSchema] = Field(default_factory=list)
    total_transactions: int = 0
    total_amount: float = 0.0
    error: Optional[Type[Exception]] = None
