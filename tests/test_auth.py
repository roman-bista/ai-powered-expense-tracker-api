"""Test registration and login API endpoints."""


def test_register_user_success(client, sample_user):
    """Test successful user registration."""

    response = client.post("/api/v1/auth/register", json=sample_user)

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["message"] == "User registered successfully"
    assert response_data["user"]["email"] == sample_user["email"]
    assert response_data["user"]["phone_number"] == sample_user["phone_number"]

    # Ensure sensitive password fields are not exposed.
    assert "password" not in response_data["user"]
    assert "hashed_password" not in response_data["user"]


def test_register_duplicate_email(client, sample_user):
    """Test registration with an already registered email."""

    first_response = client.post("/api/v1/auth/register", json=sample_user)

    assert first_response.status_code == 201

    duplicate_user = sample_user.copy()
    duplicate_user["phone_number"] = "9811111111"

    response = client.post("/api/v1/auth/register", json=duplicate_user)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_register_duplicate_phone(client, sample_user):
    """Test registration with an already registered phone number."""

    first_response = client.post("/api/v1/auth/register", json=sample_user)

    assert first_response.status_code == 201

    duplicate_user = sample_user.copy()
    duplicate_user["email"] = "another@example.com"

    response = client.post("/api/v1/auth/register", json=duplicate_user)

    assert response.status_code == 409
    assert response.json()["detail"] == "Phone number already registered"


def test_register_invalid_email(client, sample_user):
    """Test registration with an invalid email."""

    invalid_user = sample_user.copy()
    invalid_user["email"] = "not-an-email"

    response = client.post("/api/v1/auth/register", json=invalid_user)

    assert response.status_code == 422


def test_register_short_password(client, sample_user):
    """Test registration with a short password."""

    invalid_user = sample_user.copy()
    invalid_user["password"] = "123"

    response = client.post("/api/v1/auth/register", json=invalid_user)

    assert response.status_code == 422


def test_register_invalid_phone(client, sample_user):
    """Test registration with an invalid phone number."""

    invalid_user = sample_user.copy()
    invalid_user["phone_number"] = "98000000"

    response = client.post("/api/v1/auth/register", json=invalid_user)

    assert response.status_code == 422


def test_register_missing_email(client, sample_user):
    """Test registration without an email field."""

    invalid_user = sample_user.copy()
    invalid_user.pop("email")

    response = client.post("/api/v1/auth/register", json=invalid_user)

    assert response.status_code == 422
