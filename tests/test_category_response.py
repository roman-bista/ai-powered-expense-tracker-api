"""
Tests for the CategoryResponse Pydantic schema.

Responsibilities:
- Verify valid category data can be converted into a response.
- Verify invalid category types are rejected.
- Verify SQLAlchemy model attributes can be read by Pydantic.
"""

import pytest
from pydantic import ValidationError

from app.models.category import Category
from app.schemas.category import CategoryResponse


def test_category_response_from_dict():
    """Verify CategoryResponse accepts valid dictionary data."""

    # Arrange
    data = {
        "id": 1,
        "user_id": 5,
        "name": "Salary",
        "type": "income",
    }

    # Act
    response = CategoryResponse.model_validate(data)

    # Assert
    assert response.id == 1
    assert response.user_id == 5
    assert response.name == "Salary"
    assert response.type == "income"


def test_category_response_from_sqlalchemy():
    """Verify CategoryResponse reads attributes from a SQLAlchemy model."""

    # Arrange
    category = Category(
        id=1,
        user_id=5,
        name="Salary",
        type="income",
    )

    # Act
    response = CategoryResponse.model_validate(category)

    # Assert
    assert response.id == 1
    assert response.user_id == 5
    assert response.name == "Salary"
    assert response.type == "income"


def test_category_response_rejects_invalid_type():
    """Verify invalid category types raise a validation error."""

    # Arrange
    data = {
        "id": 1,
        "user_id": 5,
        "name": "Salary",
        "type": "transfer",
    }

    # Act & Assert
    with pytest.raises(ValidationError):
        CategoryResponse.model_validate(data)
