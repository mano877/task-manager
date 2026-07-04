from fastapi import HTTPException, status

from app.database.connection import execute_insert, execute_query_one
from app.middleware.auth import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.schemas.auth import UserLogin, UserRegister
from app.utils.logger import logger


def register_user(data: UserRegister) -> dict:
    """Register a new user."""
    # Check if username exists
    existing = execute_query_one(
        "SELECT id FROM users WHERE username = %s OR email = %s",
        (data.username, data.email),
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered",
        )

    hashed_pw = hash_password(data.password)
    user_id = execute_insert(
        "INSERT INTO users (username, email, hashed_password) VALUES (%s, %s, %s) RETURNING id",
        (data.username, data.email, hashed_pw),
    )

    logger.info(f"User registered: {data.username} (id={user_id})")

    token = create_access_token({"user_id": user_id, "username": data.username})
    return {"access_token": token, "token_type": "bearer"}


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
    token = create_access_token(
        {"user_id": user["id"], "username": user["username"]}
    )
    return {"access_token": token, "token_type": "bearer"}
