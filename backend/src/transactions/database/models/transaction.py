from transactions.database import Base
from transactions.utils import Category, Source
from sqlalchemy import Column, String, Float
from sqlalchemy import Enum as SQLEnum

# Create the Model for a table in the database
class Transaction(Base):
    __tablename__ = "transactions"

    tx_hash = Column(String, primary_key=True, index=True)  # hash-based deduplication
    date = Column(String, nullable=False)
    description = Column(String, nullable=False)
    category = Column(SQLEnum(Category), default=Category.UNCATEGORIZED)
    amount = Column(Float, nullable=False)
    source = Column(SQLEnum(Source), default=Source.UNKNOWN)