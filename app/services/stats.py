from datetime import datetime, timedelta, timezone

from app.database.connection import execute_query_one


def get_task_stats(user_id: int) -> dict:
    """Get completed vs pending task counts for a user (active tasks only)."""
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)

    stats = execute_query_one(
        """
        SELECT
            COUNT(*) AS total,
            COUNT(*) FILTER (WHERE completed = TRUE) AS completed,
            COUNT(*) FILTER (WHERE completed = FALSE) AS pending,
            COUNT(*) FILTER (WHERE completed_at >= %s AND completed_at < %s) AS completed_today
        FROM tasks
        WHERE user_id = %s AND archived = FALSE AND deleted_at IS NULL
        """,
        (today_start, tomorrow_start, user_id),
    )
    return {
        "total": stats["total"] if stats else 0,
        "completed": stats["completed"] if stats else 0,
        "pending": stats["pending"] if stats else 0,
        "completed_today": stats["completed_today"] if stats else 0,
    }
