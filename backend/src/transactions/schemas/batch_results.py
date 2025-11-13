from typing import List, Optional
from pydantic import BaseModel
from transactions.schemas import StatementResult

class BatchResult(BaseModel):
    num_statements_received: int
    num_statements_failed: int
    num_transactions_inserted: int
    num_duplicates_skipped: int
    total_amount_inserted: float
    errors: List[str] = []
    message: Optional[str] = None
