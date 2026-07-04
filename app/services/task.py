from datetime import datetime, timezone

from fastapi import HTTPException, status

from app.database.connection import execute_query, execute_query_one, execute_update
from app.schemas.task import TaskCreate, TaskDeadline, TaskUpdate
from app.utils.cache import cache_clear_pattern
from app.utils.logger import logger


def create_task(data: TaskCreate, user_id: int, project_id: int = None) -> dict:
    """Create a new task — project_id comes from URL automatically."""
    task = execute_query_one(
        """INSERT INTO tasks (title, description, completed, deadline, project_id, user_id, created_at, updated_at)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
           RETURNING *""",
        (
            data.title,
            data.description,
            data.completed,
            data.deadline,
            project_id,  # ← from URL, not from user input
            user_id,
            datetime.now(timezone.utc),
            datetime.now(timezone.utc),
        ),
    )
    logger.info(f"Task created: id={task['id']} by user={user_id} project={project_id}")
    cache_clear_pattern(f"tasks:user:{user_id}:*")
    return task


def get_user_tasks(user_id: int, project_id: int = None) -> list[dict]:
    """Get all tasks for a user, optionally filtered by project."""
    if project_id:
        return execute_query(
            """SELECT * FROM tasks 
               WHERE user_id = %s AND project_id = %s 
               ORDER BY created_at DESC""",
            (user_id, project_id),
        )
    return execute_query(
        "SELECT * FROM tasks WHERE user_id = %s ORDER BY created_at DESC",
        (user_id,),
    )


def get_task_by_id(task_id: int, user_id: int) -> dict:
    """Get a single task by ID, ensuring ownership."""
    task = execute_query_one(
        "SELECT * FROM tasks WHERE id = %s AND user_id = %s",
        (task_id, user_id),
    )
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task


def update_task(task_id: int, data: TaskUpdate, user_id: int) -> dict:
    """Update a task."""
    get_task_by_id(task_id, user_id)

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
    """Delete a task."""
    get_task_by_id(task_id, user_id)
    execute_update(
        "DELETE FROM tasks WHERE id = %s AND user_id = %s",
        (task_id, user_id),
    )
    logger.info(f"Task deleted: id={task_id}")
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