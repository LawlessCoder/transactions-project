
from pydantic import BaseModel, Field
from typing import List, Optional, Type
from transactions.schemas import TransactionSchema

class TransactionsObtained(BaseModel):
    header: str = ""
    transactions: List[TransactionSchema] = Field(default_factory=list)
    error: Optional[Type[Exception]] = None
