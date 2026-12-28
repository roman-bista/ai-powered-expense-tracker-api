
"""
Transaction Service

Handles transaction-related business logic.

Responsibilities:
- Create transactions.
- Update existing transactions.
- Enforce transaction business rules.
- Coordinate database operations.
"""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate, TransactionUpdate


def create_transaction(
    db: Session,
    user_id: int,
    transaction_data: TransactionCreate,
) -> Transaction:
    """Create and save a transaction for a specific user."""

    new_transaction = Transaction(
        user_id=user_id,
        amount=transaction_data.amount,
        description=transaction_data.description,
        type=transaction_data.type,
    )

    db.add(new_transaction)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    db.refresh(new_transaction)

    return new_transaction


def update_transaction(
    db: Session,
    transaction_id: int,
    user_id: int,
    update_data: TransactionUpdate,
) -> Transaction | None:
    
    """Update a transaction belonging to the authenticated user."""

    # 1. Find the transaction owned by the authenticated user.
    statement = select(Transaction).where(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id,
    )

    transaction = db.scalar(statement)

    # 2. Return None if the transaction doesn't exist or isn't owned.
    if transaction is None:
        return None

    # 3. Extract only fields explicitly provided by the client.
    update_fields = update_data.model_dump(exclude_unset=True)

    # 4. Apply the supplied changes to the database object.
    for field, value in update_fields.items():
        setattr(transaction, field, value)

    # 5. Save the changes.
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    # 6. Refresh and return the updated transaction.
    db.refresh(transaction)

    return transaction
