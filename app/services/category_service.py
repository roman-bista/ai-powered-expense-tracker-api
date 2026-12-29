"""
Category Service

Handles category-related business logic.

Responsibilities:
- Create categories for authenticated users.
- Enforce category ownership.
- Coordinate category database operations.
"""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category
from app.schemas.category import CategoryCreate


def create_category(
    db: Session,
    user_id: int,
    category_data: CategoryCreate,
) -> Category:
    """Create and save a category for a specific user."""

    # 1. Create a category and assign its owner.
    new_category = Category(
        user_id=user_id,
        name=category_data.name,
        type=category_data.type,
    )

    # 2. Add the category to the database session.
    db.add(new_category)

    # 3. Save the category in the database.
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    # 4. Load database-generated values, including the category ID.
    db.refresh(new_category)

    return new_category
