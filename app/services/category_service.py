
"""
Category Service

Handles category-related business logic.

Responsibilities:
- Create categories for authenticated users.
- Update categories owned by authenticated users.
- Enforce category ownership.
- Coordinate category database operations.
"""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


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


def update_category(
    db: Session,
    category_id: int,
    user_id: int,
    update_data: CategoryUpdate,
) -> Category | None:
    """Update a category belonging to the authenticated user."""

    # 1. Find the category using its ID and owner's ID.
    statement = select(Category).where(
        Category.id == category_id,
        Category.user_id == user_id,
    )

    # 2. Execute the query and retrieve the matching category.
    category = db.scalar(statement)

    # 3. Return None if the category doesn't exist or isn't owned.
    if category is None:
        return None

    # 4. Extract only the fields provided by the client.
    update_fields = update_data.model_dump(exclude_unset=True)

    # 5. Apply the supplied changes to the category.
    for field, value in update_fields.items():
        setattr(category, field, value)

    # 6. Commit the changes to the database.
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    # 7. Refresh the object with its latest database state.
    db.refresh(category)

    return category


def delete_category(
    db: Session,
    category_id: int,
    user_id: int,
) -> bool:
    """Delete a category belonging to the authenticated user."""

    # 1. Find the category and verify ownership.
    statement = select(Category).where(
        Category.id == category_id,
        Category.user_id == user_id,
    )

    # 2. Retrieve the matching category.
    category = db.scalar(statement)

    # 3. Return False if the category doesn't exist or isn't owned.
    if category is None:
        return False

    # 4. Delete the category and save the database changes.
    try:
        db.delete(category)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    # 5. Confirm successful deletion.
    return True
