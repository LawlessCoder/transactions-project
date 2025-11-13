from sqlalchemy.orm import DeclarativeBase

# Create the Base for models (how objects in Python map to tables in your db)
# Imported from ORM - Object Relational Mapper. Maps Python objects to database contents.
class Base(DeclarativeBase):
    pass
