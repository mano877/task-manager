from fastapi import APIRouter, Depends, Request

from app.middleware.auth import get_current_user_id
from app.routers.auth import limiter
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat import get_chat_response

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
@limiter.limit("20/minute")
async def chat(
    request: Request,
    data: ChatRequest,
    user_id: int = Depends(get_current_user_id),
):
    """Chat with Mr. TaskBot. Rate limited to 20 requests per minute."""
    reply = get_chat_response(data.message, user_id)
    return ChatResponse(reply=reply)
