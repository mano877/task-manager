from fastapi import APIRouter, Depends

from app.middleware.auth import get_current_user_id
from app.schemas.stats import StatsResponse
from app.services.stats import get_task_stats

router = APIRouter(prefix="/stats", tags=["Statistics"])


@router.get("", response_model=StatsResponse)
async def stats(user_id: int = Depends(get_current_user_id)):
    """Get completed vs pending task counts for the current user."""
    return get_task_stats(user_id)
