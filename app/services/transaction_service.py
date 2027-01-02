"""
Transaction Service

Handles transaction-related business logic.

Responsibilities:
- Create transactions.
- Update existing transactions.
- Delete transactions.
- Enforce transaction business rules.
- Coordinate database operations.
"""
from datetime import datetime, timedelta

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

    # 1. Create a new Transaction model instance.
    # Assign the authenticated user's ID to establish ownership.
    new_transaction = Transaction(
        user_id=user_id,
        amount=transaction_data.amount,
        description=transaction_data.description,
        type=transaction_data.type,
    )

    # 2. Add the new transaction to the current database session.
    # This stages the object for insertion; it is not saved permanently yet.
    db.add(new_transaction)

    # 3. Commit the transaction to save it in the database.
    try:
        db.commit()
    except IntegrityError:
        # Roll back the database session if a constraint is violated.
        db.rollback()
        raise

    # 4. Refresh the object to load database-generated values, such as its ID.
    db.refresh(new_transaction)

    return new_transaction


def update_transaction(
    db: Session,
    transaction_id: int,
    user_id: int,
    update_data: TransactionUpdate,
) -> Transaction | None:
    """Update a transaction belonging to the authenticated user."""

    # 1. Find the transaction using both its ID and owner's ID.
    # This prevents users from updating another user's transaction.
    statement = select(Transaction).where(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id,
    )

    # 2. Execute the query and retrieve the matching Transaction object.
    transaction = db.scalar(statement)

    # 3. Return None if the transaction doesn't exist or isn't owned.
    if transaction is None:
        return None

    # 4. Extract only the fields explicitly provided by the client.
    # exclude_unset=True prevents unspecified fields from being overwritten.
    update_fields = update_data.model_dump(exclude_unset=True)

    # 5. Apply the supplied changes to the Transaction object.
    # setattr() dynamically updates the selected model attributes.
    for field, value in update_fields.items():
        setattr(transaction, field, value)

    # 6. Commit the changes to the database.
    try:
        db.commit()
    except IntegrityError:
        # Roll back if a database constraint is violated.
        db.rollback()
        raise

    # 7. Refresh the object to retrieve its latest database state.
    db.refresh(transaction)

    return transaction


def delete_transaction(
    db: Session,
    transaction_id: int,
    user_id: int,
) -> bool:
    """Delete a transaction belonging to the authenticated user."""

    # 1. Find the transaction using both its ID and owner's ID.
    # This prevents users from deleting another user's transaction.
    statement = select(Transaction).where(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id,
    )

    # 2. Execute the query and retrieve the matching Transaction object.
    transaction = db.scalar(statement)

    # 3. Return False if the transaction doesn't exist or isn't owned.
    if transaction is None:
        return False

    # 4. Delete the transaction and commit the database change.
    try:
        db.delete(transaction)
        db.commit()
    except IntegrityError:
        # Roll back if the deletion violates a database constraint.
        db.rollback()
        raise

    # 5. Return True to indicate successful deletion.
    return True


def get_transactions_service(
    db: Session,
    user_id: int,
    start_date: datetime | None,
    end_date: datetime | None,
    transaction_type: str | None,
    skip: int,
    limit: int,
    sort_by: str,
    order: str,
) -> list[Transaction]:
    """
    Retrieve a user's transactions with optional filtering,
    dynamic sorting, and pagination.
    """

    # 1. Select only transactions belonging to the authenticated user.
    statement = select(Transaction).where(
        Transaction.user_id == user_id
    )

    # 2. Filter transactions by type when provided.
    if transaction_type is not None:
        statement = statement.where(
            Transaction.type == transaction_type
        )

    # 3. Filter transactions from the start date.
    if start_date is not None:
        statement = statement.where(
            Transaction.created_at >= start_date
        )

    # 4. Include the entire end date using an exclusive upper boundary.
    if end_date is not None:
        end_date_exclusive = end_date + timedelta(days=1)

        statement = statement.where(
            Transaction.created_at < end_date_exclusive
        )

    # 5. Map allowed sorting fields to SQLAlchemy model columns.
    sort_columns = {
        "amount": Transaction.amount,
        "created_at": Transaction.created_at,
        "id": Transaction.id,
    }

    # 6. Select the requested sorting column.
    sort_column = sort_columns[sort_by]

    # 7. Apply ascending or descending sorting.
    if order == "asc":
        statement = statement.order_by(
            sort_column.asc(),
            Transaction.id.asc(),
        )
    else:
        statement = statement.order_by(
            sort_column.desc(),
            Transaction.id.desc(),
        )

    # 8. Apply pagination after filtering and sorting.
    statement = statement.offset(skip).limit(limit)

    # 9. Execute the query and retrieve matching transactions.
    transactions = db.scalars(statement).all()

    return transactions