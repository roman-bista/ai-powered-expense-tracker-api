"""
Category API Endpoints

Handles authenticated category operations.

Responsibilities:
- Create categories for authenticated users.
- Ensure categories belong to their respective owners.
- Convert database integrity errors into HTTP responses.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryResponse
from app.services.category_service import create_category

router = APIRouter(tags=["Categories"])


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
