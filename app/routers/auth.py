from fastapi import APIRouter, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.schemas.auth import TokenResponse, UserLogin, UserRegister, UserResponse
from app.services.auth import login_user, register_user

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
    return register_user(payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get JWT token",
)
@limiter.limit("5/minute")
def login(request: Request, data: UserLogin):
    """Authenticate and receive a JWT token. Rate limited to 5/minute."""
    return login_user(data)
