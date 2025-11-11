from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import DeclarativeBase

SQLALCHEMY_DATABASE_URL = "sqlite:///data/transactions.db"

# Create the Engine for SQLAlchemy
# The connection string tells Alchemy: what type of database (sqlite) and where to find it (///data/app.db)
# sqlite://, postgresql://, mysql://, oracle://
# Path - three slashes = relative path from current directory, four slashes = absolute path
engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True, future=True)
    
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)

# Create the Base for models (how objects in Python map to tables in your db)
# Imported from ORM - Object Relational Mapper. Maps Python objects to database contents.
class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    import transactions.models
    Base.metadata.create_all(engine)
