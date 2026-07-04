import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database.connection import get_db
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserResponse
from app.services.auth import hash_password, verify_password, create_access_token

logger = logging.getLogger(__name__)
limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(payload: UserRegister):
    """Register a new user — no token generated."""
    with get_db() as conn:
        with conn.cursor() as cur:
            # Check username exists
            cur.execute(
                "SELECT id FROM users WHERE username = %s",
                (payload.username,)
            )
            if cur.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Username already taken",
                )

            # Check email exists
            cur.execute(
                "SELECT id FROM users WHERE email = %s",
                (payload.email,)
            )
            if cur.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email already registered",
                )

            # Insert new user
            cur.execute(
                """INSERT INTO users (username, email, hashed_password, created_at)
                   VALUES (%s, %s, %s, %s)
                   RETURNING id, username, email, created_at""",
                (
                    payload.username,
                    payload.email,
                    hash_password(payload.password),
                    datetime.utcnow(),
                )
            )
            user = cur.fetchone()

    logger.info("New user registered: %s", payload.username)
    return UserResponse(
        id=user[0],
        username=user[1],
        email=user[2],
        created_at=user[3],
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get JWT token",
)
@limiter.limit("5/minute")
def login(request: Request, data: UserLogin):
    """Authenticate and receive a JWT token. Rate limited to 5/minute."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, username, email, hashed_password FROM users WHERE username = %s",
                (data.username,)
            )
            user = cur.fetchone()

    if not user or not verify_password(data.password, user[3]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token({"user_id": user[0], "username": user[1]})
    logger.info("User logged in: %s", data.username)
    return TokenResponse(access_token=token)