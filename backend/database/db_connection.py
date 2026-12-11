import os

from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env file")


# SQLAlchemy Base
class Base(DeclarativeBase):
    pass


# Create database engine
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)


# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


# Database connection test
def test_connection():

    try:

        with engine.connect() as connection:

            from sqlalchemy import text

            result = connection.execute(
                text("SELECT version()")
            )

            print("PostgreSQL connection successful!")

            print(result.scalar())

            return True

    except Exception as error:

        print("Database connection failed:", error)

        return False