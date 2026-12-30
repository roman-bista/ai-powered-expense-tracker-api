"""
Category API Integration Tests

Tests category creation through the HTTP API.

Responsibilities:
- Verify authenticated category creation.
- Verify the response data.
- Verify category ownership.
"""

from decimal import Decimal

from fastapi import status

from app.models.transaction import Transaction


def register_and_login(client, user_data: dict) -> tuple[str, int]:
    """Register a user, log in, and return the JWT and user ID."""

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


def test_create_category_success(client, sample_user):
    """Test successful category creation by an authenticated user."""

    # Arrange: Register and authenticate a user.
    access_token, user_id = register_and_login(client, sample_user)

    # Prepare the category data.
    category_data = {
        "name": "Salary",
        "type": "income",
    }

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    # Act: Send a POST request to create the category.
    response = client.post(
        "/api/v1/categories/",
        json=category_data,
        headers=headers,
    )

    # Assert: Verify the API response.
    assert response.status_code == status.HTTP_201_CREATED

    response_data = response.json()

    assert response_data["name"] == "Salary"
    assert response_data["type"] == "income"
    assert response_data["user_id"] == user_id
    assert "id" in response_data


def test_create_category_unauthorized(client):
    """Test category creation without authentication."""

    category_data = {
        "name": "Salary",
        "type": "income",
    }

    response = client.post(
        "/api/v1/categories/",
        json=category_data,
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_create_duplicate_category(client, sample_user):
    """Test that a user cannot create the same category twice."""

    access_token, _ = register_and_login(client, sample_user)

    headers = {
        "Authorization": f"Bearer {access_token}",
    }

    category_data = {
        "name": "Salary",
        "type": "income",
    }

    first_response = client.post(
        "/api/v1/categories/",
        json=category_data,
        headers=headers,
    )

    second_response = client.post(
        "/api/v1/categories/",
        json=category_data,
        headers=headers,
    )

    assert first_response.status_code == status.HTTP_201_CREATED
    assert second_response.status_code == status.HTTP_409_CONFLICT


def test_different_users_can_create_same_category(client):
    """Different users can create categories with the same name and type."""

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
    token_b, user_id_b = register_and_login(client, user_b)

    category_data = {
        "name": "Salary",
        "type": "income",
    }

    response_a = client.post(
        "/api/v1/categories/",
        json=category_data,
        headers={"Authorization": f"Bearer {token_a}"},
    )

    response_b = client.post(
        "/api/v1/categories/",
        json=category_data,
        headers={"Authorization": f"Bearer {token_b}"},
    )

    assert response_a.status_code == status.HTTP_201_CREATED
    assert response_b.status_code == status.HTTP_201_CREATED

    assert response_a.json()["user_id"] == user_id_a
    assert response_b.json()["user_id"] == user_id_b
    assert response_a.json()["id"] != response_b.json()["id"]



def test_get_categories_success(client, sample_user):
    """Test retrieving categories belonging to the authenticated user."""

    access_token, user_id = register_and_login(client, sample_user)

    headers = {"Authorization": f"Bearer {access_token}"}

    client.post(
        "/api/v1/categories/",
        json={"name": "Salary", "type": "income"},
        headers=headers,
    )

    client.post(
        "/api/v1/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers,
    )

    response = client.get(
        "/api/v1/categories/",
        headers=headers,
    )

    assert response.status_code == status.HTTP_200_OK

    categories = response.json()

    assert len(categories) == 2
    assert categories[0]["user_id"] == user_id
    assert categories[1]["user_id"] == user_id


def test_get_categories_unauthorized(client):
    """Test retrieving categories without authentication."""

    response = client.get("/api/v1/categories/")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_categories_empty(client, sample_user):
    """Test retrieving categories when the user has none."""

    access_token, _ = register_and_login(client, sample_user)

    response = client.get(
        "/api/v1/categories/",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


def test_get_categories_user_isolation(client):
    """Test that users cannot retrieve each other's categories."""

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

    token_a, _ = register_and_login(client, user_a)
    token_b, _ = register_and_login(client, user_b)

    client.post(
        "/api/v1/categories/",
        json={"name": "Salary", "type": "income"},
        headers={"Authorization": f"Bearer {token_a}"},
    )

    response = client.get(
        "/api/v1/categories/",
        headers={"Authorization": f"Bearer {token_b}"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []




def test_update_category_success(client):
    """Authenticated user can update their own category."""

    user_data = {
        "email": "update@example.com",
        "phone_number": "9800000010",
        "password": "password123",
    }

    token, _ = register_and_login(client, user_data)

    headers = {"Authorization": f"Bearer {token}"}

    # Create a category.
    create_response = client.post(
        "/api/v1/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers,
    )

    category_id = create_response.json()["id"]

    # Update the category.
    response = client.patch(
        f"/api/v1/categories/{category_id}",
        json={"name": "Groceries"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Groceries"
    assert response.json()["type"] == "expense"


def test_update_category_unauthorized(client):
    """Unauthenticated user cannot update a category."""

    response = client.patch(
        "/api/v1/categories/1",
        json={"name": "Groceries"},
    )

    assert response.status_code == 401


def test_update_category_not_found(client):
    """User cannot update a category that does not exist."""

    user_data = {
        "email": "notfound@example.com",
        "phone_number": "9800000011",
        "password": "password123",
    }

    token, _ = register_and_login(client, user_data)

    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/v1/categories/9999",
        json={"name": "Groceries"},
        headers=headers,
    )

    assert response.status_code == 404


def test_update_category_other_user(client):
    """User cannot update another user's category."""

    user_a = {
        "email": "usera@example.com",
        "phone_number": "9800000012",
        "password": "password123",
    }

    user_b = {
        "email": "userb@example.com",
        "phone_number": "9800000013",
        "password": "password123",
    }

    token_a, _ = register_and_login(client, user_a)
    token_b, _ = register_and_login(client, user_b)

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User A creates a category.
    create_response = client.post(
        "/api/v1/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers_a,
    )

    category_id = create_response.json()["id"]

    # User B tries to update User A's category.
    response = client.patch(
        f"/api/v1/categories/{category_id}",
        json={"name": "Travel"},
        headers=headers_b,
    )

    assert response.status_code == 404


def test_update_category_duplicate_name(client):
    """User cannot rename a category to an existing same-type category."""

    user_data = {
        "email": "duplicate@example.com",
        "phone_number": "9800000014",
        "password": "password123",
    }

    token, _ = register_and_login(client, user_data)

    headers = {"Authorization": f"Bearer {token}"}

    # Create two categories with different names.
    client.post(
        "/api/v1/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers,
    )
    second = client.post(
        "/api/v1/categories/",
        json={"name": "Travel", "type": "expense"},
        headers=headers,
    )

    category_id = second.json()["id"]

    # Rename Travel to Food.
    response = client.patch(
        f"/api/v1/categories/{category_id}",
        json={"name": "Food"},
        headers=headers,
    )

    assert response.status_code == 409


def test_delete_category_success(client, sample_user):
    """Ensure an authenticated user can delete their own category."""

    access_token, _ = register_and_login(client, sample_user)

    headers = {"Authorization": f"Bearer {access_token}"}

    create_response = client.post(
        "/api/v1/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers,
    )

    assert create_response.status_code == 201

    category_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/categories/{category_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = client.get(
        "/api/v1/categories/",
        headers=headers,
    )

    assert get_response.status_code == 200
    assert get_response.json() == []

def test_delete_category_unauthorized(client):
    """Ensure category deletion requires authentication."""

    response = client.delete("/api/v1/categories/1")

    assert response.status_code == 401

def test_delete_category_not_found(client, sample_user):
    """Ensure deleting a nonexistent category returns 404."""

    access_token, _ = register_and_login(client, sample_user)

    headers = {"Authorization": f"Bearer {access_token}"}

    response = client.delete(
        "/api/v1/categories/999",
        headers=headers,
    )

    assert response.status_code == 404


def test_delete_category_other_user(client):
    """Ensure a user cannot delete another user's category."""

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

    token_a, _ = register_and_login(client, user_a)
    token_b, _ = register_and_login(client, user_b)

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    create_response = client.post(
        "/api/v1/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers_a,
    )

    assert create_response.status_code == 201

    category_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/categories/{category_id}",
        headers=headers_b,
    )

    assert delete_response.status_code == 404

    # Confirm the original owner still has the category.
    get_response = client.get(
        "/api/v1/categories/",
        headers=headers_a,
    )

    assert len(get_response.json()) == 1
    assert get_response.json()[0]["id"] == category_id

def test_delete_category_preserves_linked_transactions(
    client,
    sample_user,
    test_db,
):
    """Ensure deleting a category preserves linked transactions."""

    # Register and authenticate the user.
    access_token, user_id = register_and_login(client, sample_user)

    headers = {"Authorization": f"Bearer {access_token}"}

    # Create a category through the API.
    category_response = client.post(
        "/api/v1/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers,
    )

    assert category_response.status_code == 201

    category_id = category_response.json()["id"]

    # Create a transaction linked to the category directly in the test DB.
    transaction = Transaction(
        user_id=user_id,
        category_id=category_id,
        amount=Decimal("500.00"),
        description="Lunch expense",
        type="expense",
    )

    test_db.add(transaction)
    test_db.commit()
    test_db.refresh(transaction)

    transaction_id = transaction.id

    # Delete the category through the API.
    delete_response = client.delete(
        f"/api/v1/categories/{category_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    # Verify the transaction still exists.
    remaining_transaction = test_db.get(Transaction, transaction_id)

    assert remaining_transaction is not None

    # Verify its category reference was cleared.
    assert remaining_transaction.category_id is None