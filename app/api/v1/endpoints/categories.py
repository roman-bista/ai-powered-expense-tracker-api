
"""
Category API Endpoints

Handles authenticated category operations.

Responsibilities:
- Create categories for authenticated users.
- Retrieve categories belonging to authenticated users.
- Update categories belonging to authenticated users.
- Enforce category ownership.
- Convert database integrity errors into HTTP responses.
"""
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.category import Category
from app.models.user import User
from app.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
)
from app.services.category_service import (
    create_category,
    delete_category,
    update_category,
)

router = APIRouter(tags=["Categories"])


# CREATE CATEGORY
@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category_endpoint(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> CategoryResponse:
    """Create a category for the authenticated user."""

    try:
        new_category = create_category(
            db=db,
            user_id=current_user.id,
            category_data=category_data,
        )
    except IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists.",
        ) from exc

    return new_category


# GET ALL CATEGORIES
@router.get(
    "/",
    response_model=list[CategoryResponse],
    status_code=status.HTTP_200_OK,
)
def get_categories_endpoint(
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> list[CategoryResponse]:
    """Retrieve categories belonging to the authenticated user."""

    statement = select(Category).where(
        Category.user_id == current_user.id
    )

    categories = db.scalars(statement).all()

    return [
        CategoryResponse.model_validate(category)
        for category in categories
    ]


# UPDATE CATEGORY
@router.patch(
    "/{category_id}",
    response_model=CategoryResponse,
    status_code=status.HTTP_200_OK,
)
def update_category_endpoint(
    category_id: int,
    update_data: CategoryUpdate,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> CategoryResponse:
    """Update a category belonging to the authenticated user."""

    try:
        updated_category = update_category(
            db=db,
            category_id=category_id,
            user_id=current_user.id,
            update_data=update_data,
        )

    except IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category with this name already exists.",
        ) from exc

    if updated_category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found.",
        )

    return updated_category 



@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_category_endpoint(
    category_id: int,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> Response:
    """Delete a category belonging to the authenticated user."""

    deleted = delete_category(
        db=db,
        category_id=category_id,
        user_id=current_user.id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found.",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
