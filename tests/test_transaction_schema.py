"""
Tests for transaction Pydantic schemas.

Verifies that valid transaction data is accepted
and invalid transaction data is rejected.
"""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.transaction import TransactionCreate, TransactionUpdate


def test_valid_transaction():
    transaction = TransactionCreate(
        amount=Decimal(500), description="Lunch", type="expense"
    )

    assert transaction.amount == Decimal(500)
    assert transaction.type == "expense"


def test_negative_amount():
    with pytest.raises(ValidationError):
        TransactionCreate(amount=Decimal(-500), description="Lunch", type="expense")


def test_zero_amount():
    with pytest.raises(ValidationError):
        TransactionCreate(amount=Decimal(0), description="Lunch", type="expense")


def test_invalid_transaction_type():
    with pytest.raises(ValidationError):
        TransactionCreate(amount=Decimal(500), description="Lunch", type="shopping")


"""
with pytest.raises(ValidationError):
    # Code that should raise ValidationError
"""


def test_empty_description():
    with pytest.raises(ValidationError):
        TransactionCreate(amount=Decimal(500), description="", type="expense")


def test_description_too_long():
    with pytest.raises(ValidationError):
        TransactionCreate(
            amount=Decimal(222),
            description="A" * 301,
            type="expense",
        )


def test_valid_transaction_update():
    update = TransactionUpdate(description="Dinner")

    assert update.description == "Dinner"
    assert update.amount is None


def test_empty_transaction_update():
    with pytest.raises(ValidationError):
        TransactionUpdate.model_validate({})


def test_transaction_update_rejects_null():
    with pytest.raises(ValidationError):
        TransactionUpdate.model_validate({"description": None})
