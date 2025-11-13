from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import Session
from transactions.database import Base

DATABASE_URL = "sqlite:///data/transactions.db"

# Create the Engine for SQLAlchemy
# The connection string tells Alchemy: what type of database (sqlite) and where to find it (///data/app.db)
# sqlite://, postgresql://, mysql://, oracle://
# Path - three slashes = relative path from current directory, four slashes = absolute path
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite only
    echo=True,
    future=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=Session
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    import transactions.database.models.transaction
    Base.metadata.create_all(bind=engine)
