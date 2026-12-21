from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from config import DATABASE_URL
if not DATABASE_URL:
    raise ValueError("Database url cot configureed")

# base class for database models
class Base(DeclarativeBase):
    pass

# create database engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping = True
)

# create database sessions
SessionLocal = sessionmaker(
    bind = engine,
    autoflush = False,
    autocommmit = False
)

# testing database connection
def test_connection():
    try:
        with engine.connect() as connection:
            print("MySQL database connected successfully!")

    except Exception as e:
        print("Database connection failed:", e)

# Create database tables
def create_tables():
    import database_models
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    test_connection()
    create_tables()