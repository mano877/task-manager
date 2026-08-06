from datetime import datetime, timedelta, timezone

from app.database.connection import execute_query
from app.utils.logger import logger


def check_upcoming_deadlines() -> None:
    """Check for tasks with approaching deadlines and log reminders."""
    now = datetime.now(timezone.utc)
    upcoming_limit = now + timedelta(hours=24)

    # Tasks with deadlines within the next 24 hours
    upcoming_tasks = execute_query(
        """
        SELECT t.id, t.title, t.deadline, t.user_id, u.username,
               COALESCE(p.title, 'No Project') AS project_title
        FROM tasks t
        JOIN users u ON t.user_id = u.id
        LEFT JOIN projects p ON t.project_id = p.id
        WHERE t.deadline IS NOT NULL
          AND t.completed = FALSE
          AND t.archived = FALSE AND t.deleted_at IS NULL
          AND t.deadline BETWEEN %s AND %s
        ORDER BY t.deadline ASC
        """,
        (now, upcoming_limit),
    )

    if upcoming_tasks:
        logger.info(f"=== DEADLINE REMINDERS: {len(upcoming_tasks)} task(s) upcoming ===")
        for task in upcoming_tasks:
            deadline = task["deadline"]
            hours_left = int((deadline - now).total_seconds() / 3600) if deadline > now else 0
            logger.info(
                f"REMINDER: User '{task['username']}' — Task '{task['title']}' "
                f"(Project: {task['project_title']}) is due in {hours_left} hour(s) "
                f"at {deadline}"
            )
    else:
        logger.debug("No upcoming deadlines in the next 24 hours.")