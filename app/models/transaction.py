"""
Transaction Model

Defines the SQLAlchemy Transaction database model.

Responsibilities:
- Store income and expense transactions.
- Link each transaction to its owner.
- Enforce database-level data constraints.
"""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Transaction(Base):
    """Represents a user's income or expense transaction."""
    
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint("amount > 0", name="check_transaction_amount_positive"),
    )

    description: Mapped[str] = mapped_column(
        String(300),
        nullable=False,
    )

    type: Mapped[str] = mapped_column(
        Enum("income", "expense", name="transaction_type"),
        nullable=False,
    )
