from datetime import datetime, timezone

from fastapi import HTTPException, status

from app.database.connection import execute_query, execute_query_one, execute_update
from app.schemas.task import TaskCreate, TaskDeadline, TaskUpdate
from app.utils.cache import cache_clear_pattern
from app.utils.logger import logger


def create_task(data: TaskCreate, user_id: int, project_id: int = None) -> dict:
    """Create a new task. project_id comes from the URL when nested under a
    project, otherwise falls back to the optional project_id in the body."""
    resolved_project_id = project_id if project_id is not None else data.project_id
    now = datetime.now(timezone.utc)
    task = execute_query_one(
        """INSERT INTO tasks (title, description, completed, completed_at, deadline, project_id, user_id, created_at, updated_at)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
           RETURNING *""",
        (
            data.title,
            data.description,
            data.completed,
            now if data.completed else None,
            data.deadline,
            resolved_project_id,
            user_id,
            now,
            now,
        ),
    )
    logger.info(f"Task created: id={task['id']} by user={user_id} project={project_id}")
    cache_clear_pattern(f"tasks:user:{user_id}:*")
    return task


def get_user_tasks(user_id: int, project_id: int = None) -> list[dict]:
    """Get all active (non-archived, non-deleted) tasks for a user, optionally filtered by project."""
    if project_id:
        return execute_query(
            """SELECT * FROM tasks
               WHERE user_id = %s AND project_id = %s AND archived = FALSE AND deleted_at IS NULL
               ORDER BY created_at DESC""",
            (user_id, project_id),
        )
    return execute_query(
        """SELECT * FROM tasks WHERE user_id = %s AND archived = FALSE AND deleted_at IS NULL
           ORDER BY created_at DESC""",
        (user_id,),
    )


def get_archived_tasks(user_id: int, project_id: int = None) -> list[dict]:
    """Get all archived (but not deleted) tasks for a user, optionally filtered by project."""
    if project_id:
        return execute_query(
            """SELECT * FROM tasks
               WHERE user_id = %s AND project_id = %s AND archived = TRUE AND deleted_at IS NULL
               ORDER BY updated_at DESC""",
            (user_id, project_id),
        )
    return execute_query(
        """SELECT * FROM tasks WHERE user_id = %s AND archived = TRUE AND deleted_at IS NULL
           ORDER BY updated_at DESC""",
        (user_id,),
    )


def get_task_by_id(task_id: int, user_id: int, include_deleted: bool = False) -> dict:
    """Get a single task by ID, ensuring ownership. Excludes soft-deleted tasks unless include_deleted=True."""
    query = "SELECT * FROM tasks WHERE id = %s AND user_id = %s"
    if not include_deleted:
        query += " AND deleted_at IS NULL"
    task = execute_query_one(query, (task_id, user_id))
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task


def update_task(task_id: int, data: TaskUpdate, user_id: int) -> dict:
    """Update a task."""
    current = get_task_by_id(task_id, user_id)

    fields = []
    params = []

    if data.title is not None:
        fields.append("title = %s")
        params.append(data.title)
    if data.description is not None:
        fields.append("description = %s")
        params.append(data.description)
    if data.completed is not None:
        fields.append("completed = %s")
        params.append(data.completed)
        if data.completed != current["completed"]:
            fields.append("completed_at = %s")
            params.append(datetime.now(timezone.utc) if data.completed else None)

    if not fields:
        return get_task_by_id(task_id, user_id)

    fields.append("updated_at = %s")
    params.append(datetime.now(timezone.utc))
    params.extend([task_id, user_id])

    task = execute_query_one(
        f"UPDATE tasks SET {', '.join(fields)} WHERE id = %s AND user_id = %s RETURNING *",
        tuple(params),
    )
    logger.info(f"Task updated: id={task_id}")
    cache_clear_pattern(f"tasks:user:{user_id}:*")
    return task


def delete_task(task_id: int, user_id: int) -> None:
    """Soft-delete a task — tasks are never immediately removed. See permanently_delete_task."""
    get_task_by_id(task_id, user_id)
    now = datetime.now(timezone.utc)
    execute_update(
        "UPDATE tasks SET deleted_at = %s, updated_at = %s WHERE id = %s AND user_id = %s",
        (now, now, task_id, user_id),
    )
    logger.info(f"Task soft-deleted: id={task_id}")
    cache_clear_pattern(f"tasks:user:{user_id}:*")


def archive_task(task_id: int, user_id: int) -> dict:
    """Archive a task."""
    get_task_by_id(task_id, user_id)
    task = execute_query_one(
        "UPDATE tasks SET archived = TRUE, updated_at = %s WHERE id = %s AND user_id = %s RETURNING *",
        (datetime.now(timezone.utc), task_id, user_id),
    )
    logger.info(f"Task archived: id={task_id}")
    cache_clear_pattern(f"tasks:user:{user_id}:*")
    return task


def restore_task(task_id: int, user_id: int) -> dict:
    """Restore an archived or soft-deleted task back to active."""
    get_task_by_id(task_id, user_id, include_deleted=True)
    task = execute_query_one(
        """UPDATE tasks SET archived = FALSE, deleted_at = NULL, updated_at = %s
           WHERE id = %s AND user_id = %s RETURNING *""",
        (datetime.now(timezone.utc), task_id, user_id),
    )
    logger.info(f"Task restored: id={task_id}")
    cache_clear_pattern(f"tasks:user:{user_id}:*")
    return task


def permanently_delete_task(task_id: int, user_id: int) -> None:
    """Permanently remove a task from the database. This cannot be undone."""
    get_task_by_id(task_id, user_id, include_deleted=True)
    execute_update(
        "DELETE FROM tasks WHERE id = %s AND user_id = %s",
        (task_id, user_id),
    )
    logger.info(f"Task permanently deleted: id={task_id}")
    cache_clear_pattern(f"tasks:user:{user_id}:*")


def set_task_deadline(task_id: int, data: TaskDeadline, user_id: int) -> dict:
    """Set a deadline for a task."""
    get_task_by_id(task_id, user_id)
    task = execute_query_one(
        """UPDATE tasks SET deadline = %s, updated_at = %s 
           WHERE id = %s AND user_id = %s RETURNING *""",
        (data.deadline, datetime.now(timezone.utc), task_id, user_id),
    )
    logger.info(f"Deadline set for task: id={task_id}, deadline={data.deadline}")
    cache_clear_pattern(f"tasks:user:{user_id}:*")
    return task