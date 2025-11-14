from typing import List, Optional, Type
from transactions.schemas import TransactionSchema

class TransactionsObtained:
    transactions: List[TransactionSchema] = []
    header: str = ""
    error: Optional[Type[Exception]] = None
