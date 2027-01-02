"""
Transaction API Tests

Tests transaction creation, authentication, input validation,
and user-level transaction ownership.
"""
from datetime import datetime
from decimal import Decimal

from fastapi import status

from app.models.transaction import Transaction


def register_and_login(client, user_data: dict) -> tuple[str, int]:
    """Register a user and return their JWT access token and ID."""

    register_response = client.post(
        "/api/v1/auth/register",
        json=user_data,
    )

    assert register_response.status_code == status.HTTP_201_CREATED

    user_id = register_response.json()["user"]["id"]

    login_response = client.post(
        "/api/v1/auth/login",
        json=user_data,
    )

    assert login_response.status_code == status.HTTP_200_OK

    access_token = login_response.json()["access_token"]

    return access_token, user_id


def test_create_transaction_success(client, sample_user):
    """Ensure an authenticated user can create a transaction."""

    access_token, user_id = register_and_login(client, sample_user)

    transaction_data = {
        "amount": 500,
        "description": "Lunch expense",
        "type": "expense",
    }

    headers = {"Authorization": f"Bearer {access_token}"}

    response = client.post(
        "/api/v1/transactions/",
        json=transaction_data,
        headers=headers,
    )

    assert response.status_code == status.HTTP_201_CREATED

    response_data = response.json()

    assert response_data["amount"] == "500.00"
    assert response_data["description"] == "Lunch expense"
    assert response_data["type"] == "expense"
    assert response_data["user_id"] == user_id

    assert "created_at" in response_data
    assert datetime.fromisoformat(response_data["created_at"])


def test_create_transaction_unauthorized(client):
    """Ensure transaction creation requires authentication."""

    transaction_data = {
        "amount": 500,
        "description": "Lunch expense",
        "type": "expense",
    }

    response = client.post(
        "/api/v1/transactions/",
        json=transaction_data,
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Not authenticated"


def test_create_transaction_invalid_data(client, sample_user):
    """Ensure invalid transaction amounts are rejected."""

    access_token, _ = register_and_login(client, sample_user)

    transaction_data = {
        "amount": -500,
        "description": "Lunch expense",
        "type": "expense",
    }

    headers = {"Authorization": f"Bearer {access_token}"}

    response = client.post(
        "/api/v1/transactions/",
        json=transaction_data,
        headers=headers,
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_transaction_ownership(client):
    """Ensure users can only retrieve their own transactions."""

    user_a = {
        "email": "usera@example.com",
        "phone_number": "9800000001",
        "password": "Roman@123",
    }

    user_b = {
        "email": "userb@example.com",
        "phone_number": "9800000002",
        "password": "Roman@123",
    }

    token_a, user_id_a = register_and_login(client, user_a)
    token_b, _ = register_and_login(client, user_b)

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    transaction_data = {
        "amount": 500,
        "description": "User A lunch",
        "type": "expense",
    }

    create_response = client.post(
        "/api/v1/transactions/",
        json=transaction_data,
        headers=headers_a,
    )

    assert create_response.status_code == status.HTTP_201_CREATED
    assert create_response.json()["user_id"] == user_id_a

    response_a = client.get(
        "/api/v1/transactions/",
        headers=headers_a,
    )

    assert response_a.status_code == status.HTTP_200_OK
    assert len(response_a.json()) == 1
    assert response_a.json()[0]["description"] == "User A lunch"

    response_b = client.get(
        "/api/v1/transactions/",
        headers=headers_b,
    )

    assert response_b.status_code == status.HTTP_200_OK
    assert response_b.json() == []


def test_update_transaction_success(client, sample_user):
    """Ensure a user can partially update their own transaction."""

    # 1. Register and log in.
    access_token, user_id = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create a transaction.
    transaction_data = {
        "amount": 500,
        "description": "Lunch expense",
        "type": "expense",
    }

    create_response = client.post(
        "/api/v1/transactions/",
        json=transaction_data,
        headers=headers,
    )

    assert create_response.status_code == 201
    transaction_id = create_response.json()["id"]

    # 3. Update only the amount.
    update_response = client.patch(
        f"/api/v1/transactions/{transaction_id}",
        json={"amount": 1500},
        headers=headers,
    )

    # 4. Verify the response.
    assert update_response.status_code == 200

    updated_data = update_response.json()

    assert updated_data["id"] == transaction_id
    assert updated_data["user_id"] == user_id
    assert updated_data["amount"] == "1500.00"
    assert updated_data["description"] == "Lunch expense"
    assert updated_data["type"] == "expense"


def test_update_transaction_unauthorized(client):
    """Ensure transaction updates require authentication."""

    response = client.patch(
        "/api/v1/transactions/1",
        json={"amount": 1500},
    )

    assert response.status_code == 401


def test_update_transaction_not_found(client, sample_user):
    """Ensure users cannot update nonexistent transactions."""

    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    response = client.patch(
        "/api/v1/transactions/999",
        json={"amount": 1500},
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"


def test_update_transaction_other_user(client):
    """Ensure users cannot update another user's transaction."""

    user_a = {
        "email": "usera@example.com",
        "phone_number": "9800000001",
        "password": "Roman@123",
    }

    user_b = {
        "email": "userb@example.com",
        "phone_number": "9800000002",
        "password": "Roman@123",
    }

    # Register and log in both users.
    token_a, _ = register_and_login(client, user_a)
    token_b, _ = register_and_login(client, user_b)

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User A creates a transaction.
    create_response = client.post(
        "/api/v1/transactions/",
        json={
            "amount": 500,
            "description": "User A lunch",
            "type": "expense",
        },
        headers=headers_a,
    )

    assert create_response.status_code == 201
    transaction_id = create_response.json()["id"]

    # User B attempts to update User A's transaction.
    update_response = client.patch(
        f"/api/v1/transactions/{transaction_id}",
        json={"amount": 1500},
        headers=headers_b,
    )

    assert update_response.status_code == 404


def test_update_transaction_invalid_data(client, sample_user):
    """Ensure invalid transaction updates are rejected."""

    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    create_response = client.post(
        "/api/v1/transactions/",
        json={
            "amount": 500,
            "description": "Lunch expense",
            "type": "expense",
        },
        headers=headers,
    )

    assert create_response.status_code == 201
    transaction_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/transactions/{transaction_id}",
        json={"amount": -100},
        headers=headers,
    )

    assert update_response.status_code == 422


def test_delete_transaction_success(client, sample_user):
    """Ensure a user can delete their own transaction."""

    # 1. Register and log in.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create a transaction.
    create_response = client.post(
        "/api/v1/transactions/",
        json={
            "amount": 500,
            "description": "Lunch expense",
            "type": "expense",
        },
        headers=headers,
    )

    assert create_response.status_code == 201
    transaction_id = create_response.json()["id"]

    # 3. Delete the transaction.
    delete_response = client.delete(
        f"/api/v1/transactions/{transaction_id}",
        headers=headers,
    )

    # 4. Verify successful deletion.
    assert delete_response.status_code == 204
    assert delete_response.content == b""

    # 5. Verify the transaction no longer exists.
    get_response = client.get(
        "/api/v1/transactions/",
        headers=headers,
    )

    assert get_response.status_code == 200
    assert get_response.json() == []


def test_delete_transaction_unauthorized(client):
    """Ensure deleting a transaction requires authentication."""

    response = client.delete("/api/v1/transactions/1")

    assert response.status_code == 401


def test_delete_transaction_not_found(client, sample_user):
    """Ensure deleting a nonexistent transaction returns 404."""

    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    response = client.delete(
        "/api/v1/transactions/999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"


def test_delete_transaction_other_user(client):
    """Ensure a user cannot delete another user's transaction."""

    user_a = {
        "email": "usera@example.com",
        "phone_number": "9800000001",
        "password": "Roman@123",
    }

    user_b = {
        "email": "userb@example.com",
        "phone_number": "9800000002",
        "password": "Roman@123",
    }

    # 1. Register both users.
    token_a, _ = register_and_login(client, user_a)
    token_b, _ = register_and_login(client, user_b)

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 2. User A creates a transaction.
    create_response = client.post(
        "/api/v1/transactions/",
        json={
            "amount": 500,
            "description": "User A lunch",
            "type": "expense",
        },
        headers=headers_a,
    )

    assert create_response.status_code == 201
    transaction_id = create_response.json()["id"]

    # 3. User B attempts to delete User A's transaction.
    delete_response = client.delete(
        f"/api/v1/transactions/{transaction_id}",
        headers=headers_b,
    )

    assert delete_response.status_code == 404

    # 4. Verify User A's transaction still exists.
    get_response = client.get(
        "/api/v1/transactions/",
        headers=headers_a,
    )

    assert get_response.status_code == 200
    assert len(get_response.json()) == 1


def test_filter_transactions_by_income(client, sample_user):
    """Ensure only income transactions are returned when filtering by income."""

    # 1. Register and log in.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create an income transaction.
    client.post(
        "/api/v1/transactions/",
        json={
            "amount": 5000,
            "description": "Monthly salary",
            "type": "income",
        },
        headers=headers,
    )

    # 3. Create an expense transaction.
    client.post(
        "/api/v1/transactions/",
        json={
            "amount": 500,
            "description": "Lunch expense",
            "type": "expense",
        },
        headers=headers,
    )

    # 4. Request only income transactions.
    response = client.get(
        "/api/v1/transactions/?type=income",
        headers=headers,
    )

    # 5. Verify the response.
    assert response.status_code == status.HTTP_200_OK

    transactions = response.json()

    assert len(transactions) == 1
    assert transactions[0]["type"] == "income"
    assert transactions[0]["description"] == "Monthly salary"


def test_filter_transactions_by_expense(client, sample_user):
    """Ensure only expense transactions are returned when filtering."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)

    # 2. Prepare authentication headers for protected endpoints.
    headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Create an income transaction to verify it is excluded.
    income_response = client.post(
        "/api/v1/transactions/",
        json={
            "amount": 5000,
            "description": "Monthly salary",
            "type": "income",
        },
        headers=headers,
    )

    # 4. Confirm the income transaction was created successfully.
    assert income_response.status_code == status.HTTP_201_CREATED

    # 5. Create an expense transaction to verify it is included.
    expense_response = client.post(
        "/api/v1/transactions/",
        json={
            "amount": 500,
            "description": "Lunch expense",
            "type": "expense",
        },
        headers=headers,
    )

    # 6. Confirm the expense transaction was created successfully.
    assert expense_response.status_code == status.HTTP_201_CREATED

    # 7. Request transactions filtered by expense type.
    response = client.get(
        "/api/v1/transactions/?type=expense",
        headers=headers,
    )

    # 8. Verify the API request was successful.
    assert response.status_code == status.HTTP_200_OK

    # 9. Convert the JSON response into Python data.
    transactions = response.json()

    # 10. Verify only one matching transaction was returned.
    assert len(transactions) == 1

    # 11. Verify the returned transaction is an expense.
    assert transactions[0]["type"] == "expense"

    # 12. Verify the correct transaction was returned.
    assert transactions[0]["description"] == "Lunch expense"


def test_transaction_pagination(client, sample_user):
    """Ensure transaction pagination works correctly."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create 10 transactions using a loop.
    for i in range(10):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 500,
                "description": f"Expense {i}",
                "type": "expense",
            },
            headers=headers,
        )

        # 3. Verify each transaction was created successfully.
        assert create_response.status_code == 201

    # 4. Request 3 transactions after skipping the first 5.
    response = client.get(
        "/api/v1/transactions/?skip=5&limit=3",
        headers=headers,
    )

    # 5. Verify the API response.
    assert response.status_code == 200

    transactions = response.json()

    # 6. Verify exactly 3 transactions were returned.
    assert len(transactions) == 3


def test_transaction_default_pagination(client, sample_user):
    """Ensure default pagination returns a maximum of 10 transactions."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create 12 transactions using a loop.
    for i in range(12):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 500,
                "description": f"Expense {i}",
                "type": "expense",
            },
            headers=headers,
        )

        # 3. Verify each transaction was created successfully.
        assert create_response.status_code == 201

    # 4. Request transactions without pagination parameters.
    response = client.get(
        "/api/v1/transactions/",
        headers=headers,
    )

    # 5. Verify the API response.
    assert response.status_code == 200

    transactions = response.json()

    # 6. Verify the default limit returns 10 transactions.
    assert len(transactions) == 10


def test_transaction_custom_limit(client, sample_user):
    """Ensure custom pagination limit works correctly."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create 8 transactions.
    for i in range(8):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 500,
                "description": f"Expense {i}",
                "type": "expense",
            },
            headers=headers,
        )

        assert create_response.status_code == 201

    # 3. Request a maximum of 5 transactions.
    response = client.get(
        "/api/v1/transactions/?limit=5",
        headers=headers,
    )

    # 4. Verify the response.
    assert response.status_code == 200

    transactions = response.json()

    # 5. Confirm exactly 5 transactions are returned.
    assert len(transactions) == 5


def test_transaction_invalid_limit(client, sample_user):
    """Ensure API rejects a limit below the minimum allowed value."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Request transactions with an invalid limit of zero.
    response = client.get(
        "/api/v1/transactions/?limit=0",
        headers=headers,
    )

    # 3. Verify FastAPI rejects the invalid query parameter.
    assert response.status_code == 422


def test_transaction_limit_exceeds_maximum(client, sample_user):
    """Ensure API rejects a limit below the minimum allowed value."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Request transactions with an invalid limit of zero.
    response = client.get(
        "/api/v1/transactions/?limit=101",
        headers=headers,
    )

    # 3. Verify FastAPI rejects the invalid query parameter.
    assert response.status_code == 422


def test_transaction_pagination_user_isolation(client):
    """Ensure pagination never returns another user's transactions."""

    # 1. Define two different users.
    user_a = {
        "email": "pagination_a@example.com",
        "phone_number": "9800000011",
        "password": "Roman@123",
    }

    user_b = {
        "email": "pagination_b@example.com",
        "phone_number": "9800000012",
        "password": "Roman@123",
    }

    # 2. Register and authenticate both users.
    token_a, user_id_a = register_and_login(client, user_a)
    token_b, _ = register_and_login(client, user_b)

    # 3. Prepare authentication headers.
    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 4. Create 5 transactions for User A.
    for i in range(5):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 500,
                "description": f"User A Expense {i}",
                "type": "expense",
            },
            headers=headers_a,
        )

        # Verify User A's transaction was created.
        assert create_response.status_code == 201

    # 5. Create 3 transactions for User B.
    for i in range(3):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 300,
                "description": f"User B Expense {i}",
                "type": "expense",
            },
            headers=headers_b,
        )

        # Verify User B's transaction was created.
        assert create_response.status_code == 201

    # 6. User A requests up to 10 transactions.
    response = client.get(
        "/api/v1/transactions/?limit=10",
        headers=headers_a,
    )

    # 7. Verify the API request succeeded.
    assert response.status_code == 200

    # 8. Convert the JSON response into Python data.
    transactions = response.json()

    # 9. Verify User A receives only their 5 transactions.
    assert len(transactions) == 5

    # 10. Verify every returned transaction belongs to User A.
    assert all(transaction["user_id"] == user_id_a for transaction in transactions)

    # 11. Verify no User B transaction appears in the response.
    assert all(
        transaction["description"].startswith("User A") for transaction in transactions
    )


def test_transaction_pagination_skip_exceeds_total(client, sample_user):
    """Ensure pagination returns an empty list when skip exceeds available transactions."""
    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create 5 transactions.
    for i in range(5):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 500,
                "description": f"Expense {i}",
                "type": "expense",
            },
            headers=headers,
        )

        assert create_response.status_code == 201

    # 3. Request a maximum of 5 transactions.
    response = client.get(
        "/api/v1/transactions/?skip=10&limit=5",
        headers=headers,
    )

    # 4. Verify the response.
    assert response.status_code == 200

    transactions = response.json()
    assert transactions == []

def test_transaction_invalid_date_range(client, sample_user):
    """Ensure API rejects a start date later than the end date."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Request transactions with an invalid date range.
    response = client.get(
        "/api/v1/transactions/?start_date=2027-01-20&end_date=2027-01-10",
        headers=headers,
    )

    # 3. Verify the API rejects the invalid date range.
    assert response.status_code == 422
    assert response.json()["detail"] == (
        "start_date must be earlier than or equal to end_date"
    )



def test_filter_transactions_by_start_date(client, sample_user, test_db):
    """Ensure transactions before start_date are excluded."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create three transactions through the API.
    transaction_ids = []

    for i in range(3):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 500,
                "description": f"Expense {i}",
                "type": "expense",
            },
            headers=headers,
        )

        assert create_response.status_code == 201

        # Store each created transaction's database ID.
        transaction_ids.append(create_response.json()["id"])

    # 3. Assign predictable timestamps to the transactions.
    dates = [
        datetime(2027, 1, 5),
        datetime(2027, 1, 15),
        datetime(2027, 1, 25),
    ]

    for transaction_id, transaction_date in zip(transaction_ids, dates):
        transaction = test_db.get(Transaction, transaction_id)
        """Pairing two lists
                transaction_ids     dates
                1                   jan 5
                2                   jan 15
                3                   jan 25. 
                yesori match gardinxa zip() le"""
        assert transaction is not None

        transaction.created_at = transaction_date

    # 4. Save the timestamp changes.
    test_db.commit()

    # 5. Request transactions starting from January 15.
    response = client.get(
        "/api/v1/transactions/?start_date=2027-01-15",
        headers=headers,
    )

    # 6. Verify the response.
    assert response.status_code == 200

    transactions = response.json()

    # 7. Verify only January 15 and January 25 transactions are returned.
    assert len(transactions) == 2

    descriptions = [transaction["description"] for transaction in transactions]

    assert "Expense 0" not in descriptions
    assert "Expense 1" in descriptions
    assert "Expense 2" in descriptions

def test_filter_transactions_by_end_date(client, sample_user, test_db):
    """Ensure transactions after end_date are excluded."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create three transactions through the API.
    transaction_ids = []

    for i in range(3):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 500,
                "description": f"Expense {i}",
                "type": "expense",
            },
            headers=headers,
        )

        assert create_response.status_code == 201

        # Store each created transaction's database ID.
        transaction_ids.append(create_response.json()["id"])

    # 3. Assign predictable timestamps to the transactions.
    dates = [
        datetime(2027, 1, 5),
        datetime(2027, 1, 15),
        datetime(2027, 1, 25),
    ]

    # Match each transaction ID with its corresponding date.
    for transaction_id, transaction_date in zip(transaction_ids, dates):
        transaction = test_db.get(Transaction, transaction_id)

        assert transaction is not None

        transaction.created_at = transaction_date

    # 4. Save the timestamp changes.
    test_db.commit()

    # 5. Request transactions up to January 15.
    response = client.get(
        "/api/v1/transactions/?end_date=2027-01-15",
        headers=headers,
    )

    # 6. Verify the API response.
    assert response.status_code == 200

    transactions = response.json()

    # 7. Verify January 5 and January 15 are included.
    assert len(transactions) == 2

    descriptions = [transaction["description"] for transaction in transactions]

    assert "Expense 0" in descriptions
    assert "Expense 1" in descriptions
    assert "Expense 2" not in descriptions

def test_filter_transactions_by_date_range(client, sample_user, test_db):
    """Ensure only transactions within the requested date range are returned."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create four transactions through the API.
    transaction_ids = []

    for i in range(4):
        create_response = client.post(
            "/api/v1/transactions/",
            json={
                "amount": 500,
                "description": f"Expense {i}",
                "type": "expense",
            },
            headers=headers,
        )

        assert create_response.status_code == 201

        # Store each transaction's database ID.
        transaction_ids.append(create_response.json()["id"])

    # 3. Assign predictable creation timestamps.
    dates = [
        datetime(2027, 1, 5),   # Before start date
        datetime(2027, 1, 15),  # On start date
        datetime(2027, 1, 25),  # On end date
        datetime(2027, 1, 30),  # After end date
    ]

    # 4. Match transaction IDs with their respective dates.
    for transaction_id, transaction_date in zip(transaction_ids, dates):
        transaction = test_db.get(Transaction, transaction_id)

        assert transaction is not None

        transaction.created_at = transaction_date

    # 5. Save timestamp changes.
    test_db.commit()

    # 6. Request transactions between January 15 and January 25.
    response = client.get(
        "/api/v1/transactions/?start_date=2027-01-15&end_date=2027-01-25",
        headers=headers,
    )

    # 7. Verify successful response.
    assert response.status_code == 200

    transactions = response.json()

    # 8. Extract descriptions from returned transactions.
    descriptions = [
        transaction["description"] for transaction in transactions
    ]

    # 9. Verify only transactions within the date range are included.
    assert len(transactions) == 2

    assert "Expense 0" not in descriptions
    assert "Expense 1" in descriptions
    assert "Expense 2" in descriptions
    assert "Expense 3" not in descriptions


def test_end_date_includes_entire_day(client, sample_user, test_db):
    """Ensure the end date includes transactions throughout that day."""

        # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}


    # 2. Create four transactions and store their IDs.
    # 2. Create four transactions through the API.
    transaction_ids = []
    
    for i in range(4):
        create_response = client.post(
                "/api/v1/transactions/",
                json={
                    "amount": 500,
                    "description": f"Expense {i}",
                    "type": "expense",
                },
                headers=headers,
            )
    
        assert create_response.status_code == 201
    
            # Store each transaction's database ID.
        transaction_ids.append(create_response.json()["id"])


    # 3. Define four different timestamps.
    dates = [
    datetime(2027, 1, 25, 0, 0, 0),
    datetime(2027, 1, 25, 12, 30, 0),
    datetime(2027, 1, 25, 23, 59, 59),
    datetime(2027, 1, 26, 0, 0, 0),
]
  # 4. Assign timestamps to the transactions using zip().
    # 4. Match transaction IDs with their respective dates.
    for transaction_id, transaction_date in zip(transaction_ids, dates):
        transaction = test_db.get(Transaction, transaction_id)

        assert transaction is not None

        transaction.created_at = transaction_date

    # 5. Commit the timestamp changes.
    test_db.commit()

    # 6. Request transactions with end_date=2027-01-25.
    response = client.get(
    "/api/v1/transactions/?end_date=2027-01-25",
    headers=headers,
)
    assert response.status_code == 200

    # 7. Assert that the first three transactions are returned
    #    and the fourth transaction is excluded.
    transactions = response.json()
    descriptions = [
        transaction["description"] for transaction in transactions
    ]

    # 9. Verify only transactions within the date range are included.
    assert len(transactions) == 3

    assert "Expense 0" in descriptions
    assert "Expense 1" in descriptions
    assert "Expense 2" in descriptions
    assert "Expense 3" not in descriptions


def test_filter_transactions_by_type_and_date_range(
    client, sample_user, test_db
):
    """Ensure transaction type and date filters work together."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create four transactions with different types.
    transaction_data = [
        {"amount": 500, "description": "Expense 1", "type": "expense"},
        {"amount": 1000, "description": "Income 1", "type": "income"},
        {"amount": 700, "description": "Expense 2", "type": "expense"},
        {"amount": 300, "description": "Expense 3", "type": "expense"},
    ]

    transaction_ids = []

    for data in transaction_data:
        create_response = client.post(
            "/api/v1/transactions/",
            json=data,
            headers=headers,
        )

        assert create_response.status_code == 201
        transaction_ids.append(create_response.json()["id"])

    # 3. Assign predictable creation timestamps.
    dates = [
        datetime(2027, 1, 20),  # Expense 1: inside range
        datetime(2027, 1, 20),  # Income 1: inside range, wrong type
        datetime(2027, 1, 30),  # Expense 2: outside range
        datetime(2027, 1, 18),  # Expense 3: inside range
    ]

    # 4. Update transaction timestamps in the database.
    for transaction_id, transaction_date in zip(transaction_ids, dates):
        transaction = test_db.get(Transaction, transaction_id)

        assert transaction is not None
        transaction.created_at = transaction_date

    # 5. Save timestamp changes.
    test_db.commit()

    # 6. Request only expense transactions within January 15–25.
    response = client.get(
        "/api/v1/transactions/"
        "?type=expense&start_date=2027-01-15&end_date=2027-01-25",
        headers=headers,
    )

    # 7. Verify the API response.
    assert response.status_code == 200

    transactions = response.json()

    descriptions = [
        transaction["description"] for transaction in transactions
    ]

    # 8. Verify only matching transactions are returned.
    assert len(transactions) == 2

    assert "Expense 1" in descriptions
    assert "Expense 3" in descriptions

    assert "Income 1" not in descriptions
    assert "Expense 2" not in descriptions

def test_filter_transactions_invalid_type(client, sample_user):
    """Ensure invalid transaction types return HTTP 422."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Request transactions using an invalid transaction type.
    response = client.get(
        "/api/v1/transactions/?type=banana",
        headers=headers,
    )

    # 3. Verify FastAPI rejects the invalid query parameter.
    assert response.status_code == 422

    # 4. Verify the validation error identifies the type parameter.
    error_response = response.json()

    assert "detail" in error_response
    assert error_response["detail"][0]["loc"] == ["query", "type"]


def test_get_transactions_without_type_filter(client, sample_user):
    """Ensure transactions of all types are returned when no type filter is provided."""

    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Define transactions with different types.
    transaction_data = [
        {"amount": 500, "description": "Expense 1", "type": "expense"},
        {"amount": 1000, "description": "Income 1", "type": "income"},
        {"amount": 700, "description": "Expense 2", "type": "expense"},
        {"amount": 300, "description": "Expense 3", "type": "expense"},
    ]

    # 3. Create transactions through the API.
    for data in transaction_data:
        create_response = client.post(
            "/api/v1/transactions/",
            json=data,
            headers=headers,
        )

        assert create_response.status_code == 201

    # 4. Request transactions without providing the type parameter.
    response = client.get(
        "/api/v1/transactions/",
        headers=headers,
    )

    # 5. Verify the API response.
    assert response.status_code == 200

    transactions = response.json()

    # 6. Verify all four transactions are returned.
    assert len(transactions) == 4

    # 7. Verify both income and expense types are present.
    transaction_types = {
        transaction["type"] for transaction in transactions
    }

    assert transaction_types == {"income", "expense"}


def test_sort_transactions_by_amount_ascending(client,sample_user):
    
    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Define transactions with different types.
    transaction_data = [
        {"amount": 500, "description": "Expense 1", "type": "expense"},
        {"amount": 100, "description": "Income 1", "type": "income"},
        {"amount": 900, "description": "Expense 2", "type": "expense"},
        {"amount": 300, "description": "Expense 3", "type": "expense"},
    ]

    # 3. Create transactions through the API.
    for data in transaction_data:
        create_response = client.post(
            "/api/v1/transactions/",
            json=data,
            headers=headers,
        )

        assert create_response.status_code == 201

    # 4. Request transactions without providing the type parameter.
    response = client.get(
        "/api/v1/transactions/?sort_by=amount&order=asc",
        headers=headers,
    )

    # 5. Verify the API response.
    assert response.status_code == 200

    transactions = response.json()
    amounts = [Decimal(transaction["amount"]) for transaction in transactions]

    assert amounts == [
    Decimal("100.00"),
    Decimal("300.00"),
    Decimal("500.00"),
    Decimal("900.00"),
    ]


def test_sort_transactions_by_amount_descending(client,sample_user):
    
    # 1. Register and authenticate the user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Define transactions with different types.
    transaction_data = [
        {"amount": 500, "description": "Expense 1", "type": "expense"},
        {"amount": 100, "description": "Income 1", "type": "income"},
        {"amount": 900, "description": "Expense 2", "type": "expense"},
        {"amount": 300, "description": "Expense 3", "type": "expense"},
    ]

    # 3. Create transactions through the API.
    for data in transaction_data:
        create_response = client.post(
            "/api/v1/transactions/",
            json=data,
            headers=headers,
        )

        assert create_response.status_code == 201

    # 4. Request transactions without providing the type parameter.
    response = client.get(
        "/api/v1/transactions/?sort_by=amount&order=desc",
        headers=headers,
    )

    # 5. Verify the API response.
    assert response.status_code == 200

    transactions = response.json()
    amounts = [Decimal(transaction["amount"]) for transaction in transactions]

    assert amounts == [
    Decimal("900.00"),
    Decimal("500.00"),
    Decimal("300.00"),
    Decimal("100.00"),
    ]

def test_sort_transactions_by_created_at_ascending(
    client, sample_user, test_db
):
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Define transactions with different types.
    transaction_data = [
        {"amount": 500, "description": "Expense 1", "type": "expense"},
        {"amount": 100, "description": "Income 1", "type": "income"},
        {"amount": 900, "description": "Expense 2", "type": "expense"},
        {"amount": 300, "description": "Expense 3", "type": "expense"},
    ]


    transaction_ids = []

    for data in transaction_data:
        create_response = client.post(
            "/api/v1/transactions/",
            json=data,
            headers=headers,
        )

        assert create_response.status_code == 201
        transaction_ids.append(create_response.json()["id"])

    # 3. Assign predictable creation timestamps.
    dates = [
    datetime(2027, 1, 25),
    datetime(2027, 1, 5),
    datetime(2027, 1, 20),
    datetime(2027, 1, 10),
    ]

    # 4. Update transaction timestamps in the database.
    for transaction_id, transaction_date in zip(transaction_ids, dates):
        transaction = test_db.get(Transaction, transaction_id)

        assert transaction is not None
        transaction.created_at = transaction_date

    # 5. Save timestamp changes.
    test_db.commit()

    # 6. Request all transactions sorted by creation date ascending.
    response = client.get(
        "/api/v1/transactions/"
        "?sort_by=created_at&order=asc",
        headers=headers,
    )

    # 7. Verify the API response.
    assert response.status_code == 200


    transactions = response.json()
    dated = [datetime.fromisoformat(transaction["created_at"]) for transaction in transactions]

    assert dated == [
    datetime(2027, 1, 5),
    datetime(2027, 1, 10),
    datetime(2027, 1, 20),
    datetime(2027, 1, 25),
    ]


def test_sort_transactions_by_created_at_descending(
    client, sample_user, test_db
):
    # Register and authenticate a user.
    access_token, _ = register_and_login(client, sample_user)
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create four transactions through the API.
    transaction_data = [
        {"amount": 500, "description": "Expense 1", "type": "expense"},
        {"amount": 100, "description": "Income 1", "type": "income"},
        {"amount": 900, "description": "Expense 2", "type": "expense"},
        {"amount": 300, "description": "Expense 3", "type": "expense"},
    ]

    transaction_ids = []

    for data in transaction_data:
        create_response = client.post(
            "/api/v1/transactions/",
            json=data,
            headers=headers,
        )

        assert create_response.status_code == 201
        transaction_ids.append(create_response.json()["id"])

    # Assign different creation dates to test sorting.
    dates = [
        datetime(2027, 1, 25),
        datetime(2027, 1, 5),
        datetime(2027, 1, 20),
        datetime(2027, 1, 10),
    ]

    for transaction_id, transaction_date in zip(transaction_ids, dates):
        transaction = test_db.get(Transaction, transaction_id)
        assert transaction is not None
        transaction.created_at = transaction_date

    # Save the updated dates in the test database.
    test_db.commit()

    # Request all transactions sorted by creation date descending.
    response = client.get(
        "/api/v1/transactions/?sort_by=created_at&order=desc",
        headers=headers,
    )

    assert response.status_code == 200

    transactions = response.json()
    assert len(transactions) == 4

    # Convert API ISO date strings into datetime objects.
    dated = [
        datetime.fromisoformat(transaction["created_at"])
        for transaction in transactions
    ]

    # Verify newest-to-oldest ordering.
    assert dated == [
        datetime(2027, 1, 25),
        datetime(2027, 1, 20),
        datetime(2027, 1, 10),
        datetime(2027, 1, 5),
    ]