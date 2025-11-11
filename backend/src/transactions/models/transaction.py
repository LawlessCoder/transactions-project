from transactions.database import Base
from transactions.utils import Category, Source
from sqlalchemy import Column, Integer, String, Float
from sqlalchemy import Enum as SQLEnum

# Create the Model for a table in the database
class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String, primary_key=True, index=True)
    date = Column(String, nullable=False)
    description = Column(String, nullable=False)
    category = Column(SQLEnum(Category), nullable=True)
    amount = Column(Float, nullable=False)
    source = Column(SQLEnum[Source], nullable=True)
