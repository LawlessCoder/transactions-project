from abc import ABC, abstractmethod
from typing import Union, List
from transactions.utils import Source
from transactions.schemas import TransactionSchema, TransactionsObtained

class BaseParser(ABC):
    BANK_NAME: Union[str, Source] # identifier for the bank

    @classmethod
    @abstractmethod
    def matches(text: str) -> bool:
        """Return True if this parser can handle the provided text."""
        pass

    @classmethod
    @abstractmethod
    def parse(cls, text: str) -> TransactionsObtained:
        """Return a list of Transaction objects."""
        pass

    @classmethod
    @abstractmethod
    def obtain_transactions(cls, text: str) -> TransactionsObtained:
        pass

    @classmethod
    def summary(cls, transactions: List[TransactionSchema]) -> dict:
        """Generate summary info for this statement."""
        total_amount = sum(t.amount for t in transactions)
        return {
            "bank": cls.BANK_NAME,
            "total_transactions": len(transactions),
            "total_amount": round(total_amount, 2)
        }
    