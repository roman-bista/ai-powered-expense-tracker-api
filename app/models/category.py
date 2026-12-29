"""
Category database model.
Responsibilities:
- Store income and expense categories.
- Associate each category with its owner (User).
- Prevent duplicate category names for the same user and type.
"""

from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.transaction import Transaction
    from app.models.user import User


class Category(Base):
    """Represent a user's income or expense category."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Each category must belong to an existing user.
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Restrict category type to income or expense at the database level.
    type: Mapped[str] = mapped_column(
        Enum("income", "expense", name="category_type"),
        nullable=False,
    )

    # A user cannot create duplicate categories with the same name and type.
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "name",
            "type",
            name="uq_user_category_type",
        ),
    )

    # Many categories can belong to one user.
    user: Mapped["User"] = relationship(back_populates="categories")

    # One category can be associated with multiple transactions.
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="category",
    )
