import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import db, sessions
from app.security import hash_session_token


VALID_USER = {
    "email": "session@example.com",
    "password": "TestPassword123"
}


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def authenticated_user(client):
    registration = client.post(
        "/auth/register", json=VALID_USER
    )
    assert registration.status_code == 201

    login = client.post(
        "/auth/login", json=VALID_USER
    )
    assert login.status_code == 200

    return login.json()


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


# ==========================================
# Session Creation and Authentication
# ==========================================

def test_login_creates_session(authenticated_user):
    token = authenticated_user["access_token"]

    assert len(token) == 43
    assert authenticated_user["token_type"] == "bearer"

    connection = db.get_db_connection()

    try:
        session = connection.execute(
            """
            SELECT * FROM sessions
            WHERE token_hash = ?
            """,
            (hash_session_token(token),)
        ).fetchone()

        assert session is not None
        assert session["user_id"] == authenticated_user["id"]
        assert session["revoked_at"] is None
        assert (
            session["expires_at"] - session["created_at"]
            == sessions.SESSION_TTL_SECONDS
        )

    finally:
        connection.close()


def test_me_with_valid_session(client, authenticated_user):
    response = client.get(
        "/auth/me",
        headers=auth_headers(
            authenticated_user["access_token"]
        )
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": authenticated_user["id"],
        "email": authenticated_user["email"]
    }


def test_me_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_me_with_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers=auth_headers("invalid-token")
    )

    assert response.status_code == 401


def test_me_with_wrong_authorization_scheme(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Basic invalid-token"}
    )

    assert response.status_code == 401


def test_me_with_expired_session(
    client, authenticated_user, monkeypatch
):
    connection = db.get_db_connection()

    try:
        session = connection.execute(
            "SELECT expires_at FROM sessions"
        ).fetchone()

    finally:
        connection.close()

    monkeypatch.setattr(
        sessions.time,
        "time",
        lambda: session["expires_at"] + 1
    )

    response = client.get(
        "/auth/me",
        headers=auth_headers(
            authenticated_user["access_token"]
        )
    )

    assert response.status_code == 401


# ==========================================
# Logout and State Transition Testing
# ==========================================

def test_successful_logout(client, authenticated_user):
    token = authenticated_user["access_token"]

    response = client.post(
        "/auth/logout",
        headers=auth_headers(token)
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Logged out successfully"
    }

    connection = db.get_db_connection()

    try:
        session = connection.execute(
            """
            SELECT revoked_at FROM sessions
            WHERE token_hash = ?
            """,
            (hash_session_token(token),)
        ).fetchone()

        assert session["revoked_at"] is not None

    finally:
        connection.close()


def test_token_cannot_be_reused_after_logout(
    client, authenticated_user
):
    headers = auth_headers(
        authenticated_user["access_token"]
    )

    before_logout = client.get(
        "/auth/me", headers=headers
    )
    assert before_logout.status_code == 200

    logout = client.post(
        "/auth/logout", headers=headers
    )
    assert logout.status_code == 200

    after_logout = client.get(
        "/auth/me", headers=headers
    )
    assert after_logout.status_code == 401


def test_repeated_logout(client, authenticated_user):
    headers = auth_headers(
        authenticated_user["access_token"]
    )

    first = client.post(
        "/auth/logout", headers=headers
    )

    second = client.post(
        "/auth/logout", headers=headers
    )

    assert first.status_code == 200
    assert second.status_code == 401


# ==========================================
# Security Testing
# ==========================================

def test_me_does_not_expose_sensitive_data(
    client, authenticated_user
):
    response = client.get(
        "/auth/me",
        headers=auth_headers(
            authenticated_user["access_token"]
        )
    )

    assert response.status_code == 200
    assert set(response.json()) == {"id", "email"}

    assert VALID_USER["password"] not in response.text
    assert "$argon2id$" not in response.text
    assert (
        authenticated_user["access_token"]
        not in response.text
    )


def test_session_token_is_stored_as_hash(
    authenticated_user
):
    token = authenticated_user["access_token"]

    connection = db.get_db_connection()

    try:
        session = connection.execute(
            "SELECT token_hash FROM sessions"
        ).fetchone()

        assert session["token_hash"] != token
        assert len(session["token_hash"]) == 64
        assert session["token_hash"] == hash_session_token(
            token
        )

    finally:
        connection.close()


def test_multiple_sessions_are_independent(
    client, authenticated_user
):
    first_token = authenticated_user["access_token"]

    second_login = client.post(
        "/auth/login", json=VALID_USER
    )
    assert second_login.status_code == 200

    second_token = second_login.json()["access_token"]

    assert first_token != second_token

    logout = client.post(
        "/auth/logout",
        headers=auth_headers(first_token)
    )
    assert logout.status_code == 200

    first_session = client.get(
        "/auth/me",
        headers=auth_headers(first_token)
    )

    second_session = client.get(
        "/auth/me",
        headers=auth_headers(second_token)
    )

    assert first_session.status_code == 401
    assert second_session.status_code == 200
    assert (
        second_session.json()["id"]
        == authenticated_user["id"]
    )


def test_failed_login_does_not_create_session(client):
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

    connection = db.get_db_connection()

    try:
        count = connection.execute(
            "SELECT COUNT(*) FROM sessions"
        ).fetchone()[0]

        assert count == 0

    finally:
        connection.close()


# ==========================================
# Three-Value Boundary Value Analysis
# ==========================================

@pytest.mark.parametrize(
    "offset, expected_status",
    [
        (-1, 200),
        (0, 401),
        (1, 401)
    ]
)
def test_session_expiration_boundaries(
    client,
    authenticated_user,
    monkeypatch,
    offset,
    expected_status
):
    connection = db.get_db_connection()

    try:
        expires_at = connection.execute(
            "SELECT expires_at FROM sessions"
        ).fetchone()["expires_at"]

    finally:
        connection.close()

    monkeypatch.setattr(
        sessions.time,
        "time",
        lambda: expires_at + offset
    )

    response = client.get(
        "/auth/me",
        headers=auth_headers(
            authenticated_user["access_token"]
        )
    )

    assert response.status_code == expected_status


# ==========================================
# Database Integrity Testing
# ==========================================

def test_session_requires_existing_user():
    with pytest.raises(sqlite3.IntegrityError):
        sessions.create_session(999999)


def test_user_deletion_removes_sessions(
    authenticated_user
):
    connection = db.get_db_connection()

    try:
        connection.execute(
            "DELETE FROM users WHERE id = ?",
            (authenticated_user["id"],)
        )
        connection.commit()

        count = connection.execute(
            "SELECT COUNT(*) FROM sessions"
        ).fetchone()[0]

        assert count == 0

    finally:
        connection.close()


# ==========================================
# Negative and Defensive Testing
# ==========================================

def test_validate_empty_token():
    assert sessions.validate_session("") is None


def test_revoke_empty_token():
    assert sessions.revoke_session("") is False


def test_logout_with_invalid_token(client):
    response = client.post(
        "/auth/logout",
        headers=auth_headers("invalid-token")
    )

    assert response.status_code == 401


def test_logout_without_token(client):
    response = client.post("/auth/logout")

    assert response.status_code == 401
