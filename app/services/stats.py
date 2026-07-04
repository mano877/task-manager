from app.database.connection import execute_query_one


def get_task_stats(user_id: int) -> dict:
    """Get completed vs pending task counts for a user."""
    stats = execute_query_one(
        """
        SELECT
            COUNT(*) AS total,
            COUNT(*) FILTER (WHERE completed = TRUE) AS completed,
            COUNT(*) FILTER (WHERE completed = FALSE) AS pending
        FROM tasks
        WHERE user_id = %s
        """,
        (user_id,),
    )
    return {
        "total": stats["total"] if stats else 0,
        "completed": stats["completed"] if stats else 0,
        "pending": stats["pending"] if stats else 0,
    }
