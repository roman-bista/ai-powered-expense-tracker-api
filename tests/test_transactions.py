
"""
Transaction API Tests

Tests transaction creation, authentication, input validation,
and user-level transaction ownership.
"""

from fastapi import status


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
