"""
Database Session Configuration

Configures the SQLAlchemy database engine and session factory
for connecting the FastAPI application to PostgreSQL.

Responsibilities:
- Load database credentials from environment variables.
- Build the PostgreSQL connection URL.
- Create and manage the SQLAlchemy engine.
- Provide database sessions for application operations.
"""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

DB_PASSWORD = os.getenv("DB_PASSWORD")
if not DB_PASSWORD:
    raise RuntimeError("DB_PASSWORD is not configured.")


DATABASE_URL = (
    f"postgresql+psycopg://expense_user:{DB_PASSWORD}@localhost:5434/expense_tracker"
)

engine = create_engine(
    DATABASE_URL,
    echo=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def get_db():
    """Provide a database session and close it after use."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
