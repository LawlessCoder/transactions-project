from abc import ABC, abstractmethod

class BaseParser(ABC):
    bank_name: str  # identifier for the bank

    @staticmethod
    @abstractmethod
    def matches(text: str) -> bool:
        """Return True if this parser can handle the provided text."""
        pass

    @abstractmethod
    def parse(self, text: str) -> list:
        """Return a list of Transaction objects."""
        pass
