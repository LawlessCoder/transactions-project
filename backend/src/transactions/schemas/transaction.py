from pydantic import BaseModel, Field
from datetime import date
from uuid import uuid4
from typing import Optional
from transactions.utils import Category, Source

class Transaction(BaseModel):

    model_config = {
        "from_attributes": True
    }
    
    tx_hash: str = ""
    date: date
    description: str
    category: Category = Category.UNCATEGORIZED
    amount: float
    source: Source = Source.UNKNOWN
