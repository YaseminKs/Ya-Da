import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import db
from app.security import verify_password


VALID_USER = {
    "email": "user@example.com",
    "password": "TestPassword123"
}


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


# ==========================================
# Registration Tests
# ==========================================

def test_valid_registration(client):
    response = client.post(
        "/auth/register", json=VALID_USER
    )

    assert response.status_code == 201
    assert response.json()["email"] == VALID_USER["email"]
    assert isinstance(response.json()["id"], int)


def test_duplicate_email_registration(client):
    first = client.post(
        "/auth/register", json=VALID_USER
    )
    second = client.post(
        "/auth/register", json=VALID_USER
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_duplicate_email_case_insensitive(client):
    first = client.post(
        "/auth/register", json=VALID_USER
    )

    second = client.post(
        "/auth/register",
        json={
            "email": "USER@example.com",
            "password": "AnotherPassword123"
        }
    )

    assert first.status_code == 201
    assert second.status_code == 409


# ==========================================
# Login Tests
# ==========================================


def test_correct_login(client):
    registration = client.post(
        "/auth/register", json=VALID_USER
    )
    assert registration.status_code == 201

    response = client.post(
        "/auth/login", json=VALID_USER
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == registration.json()["id"]
    assert data["email"] == registration.json()["email"]
    assert isinstance(data["access_token"], str)
    assert len(data["access_token"]) == 43
    assert data["token_type"] == "bearer"

def test_wrong_password_login(client):
    registration = client.post(
        "/auth/register", json=VALID_USER
    )
    assert registration.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": VALID_USER["email"],
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid email or password"
    )


def test_unregistered_email_login(client):
    response = client.post(
        "/auth/login", json=VALID_USER
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid email or password"
    )


# ==========================================
# Security Tests
# ==========================================

def test_password_is_hashed_in_database(client):
    response = client.post(
        "/auth/register", json=VALID_USER
    )
    assert response.status_code == 201

    connection = db.get_db_connection()

    try:
        user = connection.execute(
            """
            SELECT password_hash
            FROM users
            WHERE email = ?
            """,
            (VALID_USER["email"],)
        ).fetchone()

        assert user is not None

        stored_hash = user["password_hash"]

        assert stored_hash != VALID_USER["password"]
        assert stored_hash.startswith("$argon2id$")
        assert verify_password(
            VALID_USER["password"], stored_hash
        ) is True

    finally:
        connection.close()

def test_login_does_not_expose_password(client):
    registration = client.post(
        "/auth/register", json=VALID_USER
    )
    assert registration.status_code == 201

    response = client.post(
        "/auth/login", json=VALID_USER
    )

    assert response.status_code == 200

    assert set(response.json()) == {
        "id",
        "email",
        "access_token",
        "token_type"
    }

    assert "password" not in response.json()
    assert "password_hash" not in response.json()
    assert VALID_USER["password"] not in response.text
    assert "$argon2id$" not in response.text

    response = client.post(
        "/auth/register", json=VALID_USER
    )

    assert response.status_code == 201
    assert set(response.json()) == {"id", "email"}
    assert VALID_USER["password"] not in response.text


def test_login_does_not_expose_password(client):
    registration = client.post(
        "/auth/register", json=VALID_USER
    )
    assert registration.status_code == 201

    response = client.post(
        "/auth/login", json=VALID_USER
    )

    assert response.status_code == 200

    assert set(response.json()) == {
        "id",
        "email",
        "access_token",
        "token_type"
    }

    assert "password" not in response.json()
    assert "password_hash" not in response.json()
    assert VALID_USER["password"] not in response.text
    assert "$argon2id$" not in response.text



def test_sql_injection_login(client):
    registration = client.post(
        "/auth/register", json=VALID_USER
    )
    assert registration.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": VALID_USER["email"],
            "password": "' OR '1'='1"
        }
    )

    assert response.status_code == 401


# ==========================================
# Equivalence Partitioning
# ==========================================

@pytest.mark.parametrize(
    "email",
    [
        "invalid-email",
        "user@",
        "@example.com",
        ""
    ]
)
def test_invalid_email_registration(client, email):
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 422


# ==========================================
# Boundary Value Analysis
# ==========================================

@pytest.mark.parametrize(
    "password_length, expected_status",
    [
        (7, 422),
        (8, 201),
        (9, 201),
        (127, 201),
        (128, 201),
        (129, 422)
    ]
)
def test_password_length_boundaries(
    client, password_length, expected_status
):
    response = client.post(
        "/auth/register",
        json={
            "email": "boundary@example.com",
            "password": "A" * password_length
        }
    )

    assert response.status_code == expected_status
def test_validation_error_does_not_expose_password(client):
    password = "Secret1"

    response = client.post(
        "/auth/register",
        json={
            "email": "user@example.com",
            "password": password
        }
    )

    assert response.status_code == 422
    assert password not in response.text


def test_sql_injection_email_rejected(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "' OR 1=1 --",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 422

def test_registration_does_not_expose_password(client):
    response = client.post(
        "/auth/register", json=VALID_USER
    )

    assert response.status_code == 201
    assert set(response.json()) == {"id", "email"}

    assert "password" not in response.json()
    assert "password_hash" not in response.json()
    assert VALID_USER["password"] not in response.text
    assert "$argon2id$" not in response.text
