from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import Session

# 1. Create the Engine for SQLAlchemy
# The connection string tells Alchemy: what type of database (sqlite) and where to find it (///data/app.db)
# sqlite://, postgresql://, mysql://, oracle://
# Path - three slashes = relative path from current directory, four slashes = absolute path
engine = create_engine("sqlite:///data/app.db")

# 2. Create the Base for models
# Imported from ORM - Object Relational Mapper. Maps Python objects to database contents.
Base = declarative_base()

# 3. Create the Model for a table in the database
class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True)
    date = Column(String)
    category = Column(String)
    amount = Column(Float)   
    
# 4. Create helper functions
def init_db():
    Base.metadata.create_all(engine)

# Get a session to interact with database
# Session is the conversation with the database
# You can perform CRUD operations using the Session object
def get_session():
    return Session(engine)
