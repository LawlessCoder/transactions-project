from typing import List, Optional
from pydantic import BaseModel
from src.transactions.schemas import StatementResult

class BatchResult(BaseModel):
    statements: List[StatementResult]
    total_transactions: int
    total_amount: float
    failed_files: Optional[List[str]] = []
