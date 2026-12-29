"""
Category Model

Defines the SQLAlchemy Category database model.

Responsibilities:
- Store income and expense categories.
- Associate each category with its owner.
- Prevent duplicate categories for the same user and type.
Enum: Restricts a column to predefined values.
UniqueConstraint: Prevents duplicate combinations of values.
ForeignKey("users.id") means the value must reference an existing user's id.
nullable=False means every category must have an owner.
"""

from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.transaction import Transaction
    from app.models.user import User


class Category(Base):
    """Represents a user's income or expense category."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    type: Mapped[str] = mapped_column(
        Enum("income", "expense", name="category_type"),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "name",
            "type",
            name="uq_user_category_type",
        ),
    )

    # Connect this category to its owner.This creates an ORM relationship between Category and User.
    user: Mapped["User"] = relationship(back_populates="categories")

    # One category can be used by multiple transactions.
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="category",
    )
