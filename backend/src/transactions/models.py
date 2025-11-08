from transactions.database import Base
from sqlalchemy import Column, Integer, String, Float

# Create the Model for a table in the database
class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True)
    date = Column(String)
    category = Column(String)
    amount = Column(Float)
