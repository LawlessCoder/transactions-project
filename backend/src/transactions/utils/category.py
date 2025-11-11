from enum import Enum
from typing import List

class Category(str, Enum):
    # Living Expenses
    GROCERIES = "groceries"
    RENT = "rent"
    HOUSEHOLD = "household"
    HOME_IMPROVEMENT = "home improvement"
    UTILITIES = "utilities"

    # Transportation
    TRANSPORTATION = "transportation"
    CAR_MAINTENANCE = "car maintenance"
    TRAVEL = "travel"

    # Personal
    SHOPPING = "shopping"
    CLOTHING = "clothing"
    ENTERTAINMENT = "entertainment"
    DINING = "dining"

    # Health & Safety
    MEDICAL = "medical"
    HEALTH = "health"
    INSURANCE = "insurance"
    
    # Obligations
    TAXES = "taxes"
    EDUCATION = "education"

    # Miscellaneous
    OTHER = "other"
    UNCATEGORIZED = "uncategorized"

    @classmethod
    def list(cls) -> List[str]:
        return [c.value for c in cls]
    
    def label(self) -> str:
        return self.value.replace("_", " ").title()
