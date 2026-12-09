import sqlite3

from fastapi import APIRouter, HTTPException, status

from app.db import get_db_connection
from app.schemas import UserRegister, UserLogin, UserResponse
from app.security import hash_password, verify_password


router = APIRouter(prefix="/auth", tags=["Authentication"])

DUMMY_HASH = hash_password("dummy-password-for-verification")


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(user: UserRegister):
    email = user.email.lower()
    password_hash = hash_password(user.password)

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (email, password_hash)
            VALUES (?, ?)
            """,
            (email, password_hash)
        )

        connection.commit()

        return {
            "id": cursor.lastrowid,
            "email": email
        }

    except sqlite3.IntegrityError:
        connection.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    finally:
        connection.close()


@router.post(
    "/login",
    response_model=UserResponse
)
def login(user: UserLogin):
    email = user.email.lower()
    connection = get_db_connection()

    try:
        stored_user = connection.execute(
            """
            SELECT id, email, password_hash
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

    finally:
        connection.close()

    stored_hash = (
        stored_user["password_hash"]
        if stored_user is not None
        else DUMMY_HASH
    )

    valid_password = verify_password(
        user.password,
        stored_hash
    )

    if stored_user is None or not valid_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    return {
        "id": stored_user["id"],
        "email": stored_user["email"]
    }