"""
Database Base

Defines the shared SQLAlchemy declarative base
used by all database models.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
