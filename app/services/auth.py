from fastapi import HTTPException, status

from app.database.connection import execute_query_one
from app.middleware.auth import create_access_token, hash_password, verify_password
from app.schemas.auth import UserLogin, UserRegister
from app.utils.logger import logger


def register_user(data: UserRegister) -> dict:
    """Register a new user. Returns the created user's public profile (no token)."""
    if execute_query_one("SELECT id FROM users WHERE username = %s", (data.username,)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already taken",
        )
    if execute_query_one("SELECT id FROM users WHERE email = %s", (data.email,)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    user = execute_query_one(
        """INSERT INTO users (username, email, hashed_password)
           VALUES (%s, %s, %s)
           RETURNING id, username, email, created_at""",
        (data.username, data.email, hash_password(data.password)),
    )

    logger.info(f"User registered: {data.username} (id={user['id']})")
    return user


def login_user(data: UserLogin) -> dict:
    """Authenticate a user and return a JWT token."""
    user = execute_query_one(
        "SELECT id, username, email, hashed_password FROM users WHERE username = %s",
        (data.username,),
    )
    if not user or not verify_password(data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    logger.info(f"User logged in: {data.username}")
    token = create_access_token({"user_id": user["id"], "username": user["username"]})
    return {"access_token": token, "token_type": "bearer"}
