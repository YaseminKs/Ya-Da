import time

from app.db import get_db_connection
from app.security import (
    generate_session_token,
    hash_session_token
)


SESSION_TTL_SECONDS = 60 * 60


def create_session(user_id: int) -> str:
    token = generate_session_token()
    token_hash = hash_session_token(token)

    created_at = int(time.time())
    expires_at = created_at + SESSION_TTL_SECONDS

    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO sessions (
                user_id,
                token_hash,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                token_hash,
                created_at,
                expires_at
            )
        )

        connection.commit()

        return token

    finally:
        connection.close()


def validate_session(token: str) -> dict | None:
    if not token:
        return None

    token_hash = hash_session_token(token)
    current_time = int(time.time())

    connection = get_db_connection()

    try:
        user = connection.execute(
            """
            SELECT users.id, users.email
            FROM sessions
            JOIN users
                ON sessions.user_id = users.id
            WHERE sessions.token_hash = ?
                AND sessions.revoked_at IS NULL
                AND sessions.expires_at > ?
            """,
            (token_hash, current_time)
        ).fetchone()

        if user is None:
            return None

        return dict(user)

    finally:
        connection.close()


def revoke_session(token: str) -> bool:
    if not token:
        return False

    token_hash = hash_session_token(token)
    current_time = int(time.time())

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE sessions
            SET revoked_at = ?
            WHERE token_hash = ?
                AND revoked_at IS NULL
                AND expires_at > ?
            """,
            (
                current_time,
                token_hash,
                current_time
            )
        )

        connection.commit()

        return cursor.rowcount == 1

    finally:
        connection.close()
