from datetime import datetime, timezone

from app.services.my_task import get_my_tasks_workspace_summary
from app.services.project import get_projects_workspace_summary


def get_workspace_summary(user_id: int) -> dict:
    """Compact snapshot of a user's current workspace (My Tasks + Projects),
    for the Chat page's welcome message and the AI assistant's system
    context. Composes get_my_tasks_workspace_summary and
    get_projects_workspace_summary — no business logic is duplicated here.
    """
    return {
        "generated_at": datetime.now(timezone.utc),
        "my_tasks": get_my_tasks_workspace_summary(user_id),
        "projects": get_projects_workspace_summary(user_id),
    }
