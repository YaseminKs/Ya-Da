import sqlite3

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status
)
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from app.db import get_db_connection
from app.schemas import (
    UserRegister,
    UserLogin,
    UserResponse,
    LoginResponse,
    LogoutResponse
)
from app.security import hash_password, verify_password
from app.sessions import (
    create_session,
    validate_session,
    revoke_session
)


router = APIRouter(prefix="/auth", tags=["Authentication"])

DUMMY_HASH = hash_password("dummy-password-for-verification")

bearer_scheme = HTTPBearer(auto_error=False)


def unauthorized_exception():
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired session",
        headers={"WWW-Authenticate": "Bearer"}
    )


def get_session_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    )
) -> str:
    if credentials is None:
        raise unauthorized_exception()

    return credentials.credentials


def get_current_user(
    token: str = Depends(get_session_token)
) -> dict:
    user = validate_session(token)

    if user is None:
        raise unauthorized_exception()

    return user


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK 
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
    response_model=LoginResponse
)
def login(user: UserLogin, response: Response):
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

    token = create_session(stored_user["id"])

    response.headers["Cache-Control"] = "no-store"

    return {
        "id": stored_user["id"],
        "email": stored_user["email"],
        "access_token": token,
        "token_type": "bearer"
    }


@router.get(
    "/me",
    response_model=UserResponse
)
def me(
    current_user: dict = Depends(get_current_user)
):
    return current_user


@router.post(
    "/logout",
    response_model=LogoutResponse
)
def logout(
    token: str = Depends(get_session_token)
):
    if not revoke_session(token):
        raise unauthorized_exception()

    return {
        "message": "Logged out successfully"
    }
#git add app/auth.py
#git commit -m "Fix: restore correct registration status code"
#git push