from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import HTTPException, status

from app.database.connection import execute_query, execute_query_one, execute_update
from app.schemas.my_task import (
    MyTaskCreate,
    MyTaskPriority,
    MyTaskSortField,
    MyTaskStatus,
    MyTaskUpdate,
    SortOrder,
)
from app.utils.cache import cache_clear_pattern
from app.utils.logger import logger

# Plain column sort vs. a rank expression for fields whose natural order
# isn't alphabetical (priority: low < medium < high; status: workflow order).
_SORT_EXPRESSIONS = {
    MyTaskSortField.CREATED_AT: "created_at",
    MyTaskSortField.UPDATED_AT: "updated_at",
    MyTaskSortField.DUE_DATE: "due_date",
    MyTaskSortField.TITLE: "title",
    MyTaskSortField.PRIORITY: "CASE priority WHEN 'low' THEN 1 WHEN 'medium' THEN 2 WHEN 'high' THEN 3 ELSE 0 END",
    MyTaskSortField.STATUS: "CASE status WHEN 'todo' THEN 1 WHEN 'in_progress' THEN 2 WHEN 'done' THEN 3 ELSE 0 END",
}


def _clear_cache(user_id: int) -> None:
    cache_clear_pattern(f"my_tasks:user:{user_id}:*")


def create_my_task(data: MyTaskCreate, user_id: int) -> dict:
    """Create a personal task — never associated with a project."""
    now = datetime.now(timezone.utc)
    is_done = data.status == MyTaskStatus.DONE
    task = execute_query_one(
        """INSERT INTO my_tasks
               (title, description, status, priority, due_date, category, tags, archived, completed_at, user_id, created_at, updated_at)
           VALUES (%s, %s, %s, %s, %s, %s, %s, FALSE, %s, %s, %s, %s)
           RETURNING *""",
        (
            data.title,
            data.description,
            data.status.value,
            data.priority.value,
            data.due_date,
            data.category,
            data.tags,
            now if is_done else None,
            user_id,
            now,
            now,
        ),
    )
    logger.info(f"My task created: id={task['id']} by user={user_id}")
    _clear_cache(user_id)
    return task


def list_my_tasks(
    user_id: int,
    *,
    search: Optional[str] = None,
    task_status: Optional[MyTaskStatus] = None,
    priority: Optional[MyTaskPriority] = None,
    archived: Optional[bool] = None,
    category: Optional[str] = None,
    tag: Optional[str] = None,
    due_before: Optional[datetime] = None,
    due_after: Optional[datetime] = None,
    overdue: Optional[bool] = None,
    deleted: bool = False,
    sort_by: MyTaskSortField = MyTaskSortField.CREATED_AT,
    sort_order: SortOrder = SortOrder.DESC,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[dict], int]:
    """List personal tasks with search, filters, sorting and pagination.

    By default only active/archived (non-deleted) tasks are returned; pass
    deleted=True to view the trash instead.
    """
    conditions = ["user_id = %s", "deleted_at IS NOT NULL" if deleted else "deleted_at IS NULL"]
    params: list = [user_id]

    if search:
        conditions.append("(title ILIKE %s OR description ILIKE %s)")
        like = f"%{search}%"
        params.extend([like, like])
    if task_status is not None:
        conditions.append("status = %s")
        params.append(task_status.value)
    if priority is not None:
        conditions.append("priority = %s")
        params.append(priority.value)
    if archived is not None:
        conditions.append("archived = %s")
        params.append(archived)
    if category is not None:
        conditions.append("category = %s")
        params.append(category)
    if tag is not None:
        conditions.append("%s = ANY(tags)")
        params.append(tag)
    if due_before is not None:
        conditions.append("due_date IS NOT NULL AND due_date <= %s")
        params.append(due_before)
    if due_after is not None:
        conditions.append("due_date IS NOT NULL AND due_date >= %s")
        params.append(due_after)
    if overdue:
        conditions.append("due_date IS NOT NULL AND due_date < %s AND status != 'done'")
        params.append(datetime.now(timezone.utc))

    where_clause = " AND ".join(conditions)

    total_row = execute_query_one(
        f"SELECT COUNT(*) AS count FROM my_tasks WHERE {where_clause}",
        tuple(params),
    )
    total = total_row["count"] if total_row else 0

    sort_expr = _SORT_EXPRESSIONS[sort_by]
    order_dir = "ASC" if sort_order == SortOrder.ASC else "DESC"
    offset = (page - 1) * page_size

    items = execute_query(
        f"""SELECT * FROM my_tasks
            WHERE {where_clause}
            ORDER BY {sort_expr} {order_dir}, id DESC
            LIMIT %s OFFSET %s""",
        tuple(params + [page_size, offset]),
    )
    return items, total


def get_my_task_by_id(task_id: int, user_id: int, include_deleted: bool = False) -> dict:
    """Get a single personal task, ensuring ownership. Excludes soft-deleted tasks unless include_deleted=True."""
    query = "SELECT * FROM my_tasks WHERE id = %s AND user_id = %s"
    if not include_deleted:
        query += " AND deleted_at IS NULL"
    task = execute_query_one(query, (task_id, user_id))
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task


def update_my_task(task_id: int, data: MyTaskUpdate, user_id: int) -> dict:
    """Partially update a personal task."""
    current = get_my_task_by_id(task_id, user_id)

    fields = []
    params: list = []

    if data.title is not None:
        fields.append("title = %s")
        params.append(data.title)
    if data.description is not None:
        fields.append("description = %s")
        params.append(data.description)
    if data.status is not None:
        fields.append("status = %s")
        params.append(data.status.value)
        if data.status.value != current["status"]:
            fields.append("completed_at = %s")
            params.append(datetime.now(timezone.utc) if data.status == MyTaskStatus.DONE else None)
    if data.priority is not None:
        fields.append("priority = %s")
        params.append(data.priority.value)
    if data.due_date is not None:
        fields.append("due_date = %s")
        params.append(data.due_date)
    if data.category is not None:
        fields.append("category = %s")
        params.append(data.category)
    if data.tags is not None:
        fields.append("tags = %s")
        params.append(data.tags)

    if not fields:
        return get_my_task_by_id(task_id, user_id)

    fields.append("updated_at = %s")
    params.append(datetime.now(timezone.utc))
    params.extend([task_id, user_id])

    task = execute_query_one(
        f"""UPDATE my_tasks SET {', '.join(fields)}
            WHERE id = %s AND user_id = %s AND deleted_at IS NULL RETURNING *""",
        tuple(params),
    )
    logger.info(f"My task updated: id={task_id}")
    _clear_cache(user_id)
    return task


def delete_my_task(task_id: int, user_id: int) -> None:
    """Soft-delete a personal task (sets deleted_at instead of removing the row)."""
    get_my_task_by_id(task_id, user_id)
    now = datetime.now(timezone.utc)
    execute_update(
        "UPDATE my_tasks SET deleted_at = %s, updated_at = %s WHERE id = %s AND user_id = %s",
        (now, now, task_id, user_id),
    )
    logger.info(f"My task soft-deleted: id={task_id}")
    _clear_cache(user_id)


def archive_my_task(task_id: int, user_id: int) -> dict:
    """Archive a personal task."""
    get_my_task_by_id(task_id, user_id)
    task = execute_query_one(
        "UPDATE my_tasks SET archived = TRUE, updated_at = %s WHERE id = %s AND user_id = %s RETURNING *",
        (datetime.now(timezone.utc), task_id, user_id),
    )
    logger.info(f"My task archived: id={task_id}")
    _clear_cache(user_id)
    return task


def restore_my_task(task_id: int, user_id: int) -> dict:
    """Restore an archived or soft-deleted personal task back to active."""
    get_my_task_by_id(task_id, user_id, include_deleted=True)
    task = execute_query_one(
        """UPDATE my_tasks SET archived = FALSE, deleted_at = NULL, updated_at = %s
           WHERE id = %s AND user_id = %s RETURNING *""",
        (datetime.now(timezone.utc), task_id, user_id),
    )
    logger.info(f"My task restored: id={task_id}")
    _clear_cache(user_id)
    return task


def permanently_delete_my_task(task_id: int, user_id: int) -> None:
    """Permanently remove a personal task from the database. This cannot be undone."""
    get_my_task_by_id(task_id, user_id, include_deleted=True)
    execute_update(
        "DELETE FROM my_tasks WHERE id = %s AND user_id = %s",
        (task_id, user_id),
    )
    logger.info(f"My task permanently deleted: id={task_id}")
    _clear_cache(user_id)


def get_my_task_categories(user_id: int) -> list[str]:
    """List distinct categories in use across the user's (non-deleted) personal tasks."""
    rows = execute_query(
        """SELECT DISTINCT category FROM my_tasks
           WHERE user_id = %s AND category IS NOT NULL AND deleted_at IS NULL
           ORDER BY category""",
        (user_id,),
    )
    return [row["category"] for row in rows]


def get_my_task_tags(user_id: int) -> list[str]:
    """List distinct tags in use across the user's (non-deleted) personal tasks."""
    rows = execute_query(
        """SELECT DISTINCT unnest(tags) AS tag FROM my_tasks
           WHERE user_id = %s AND deleted_at IS NULL
           ORDER BY tag""",
        (user_id,),
    )
    return [row["tag"] for row in rows]


def get_my_task_stats(user_id: int) -> dict:
    """Dashboard statistics for the current user's personal tasks."""
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)

    row = execute_query_one(
        """
        SELECT
            COUNT(*) FILTER (WHERE deleted_at IS NULL) AS total,
            COUNT(*) FILTER (WHERE deleted_at IS NULL AND archived = FALSE) AS active,
            COUNT(*) FILTER (WHERE deleted_at IS NULL AND archived = TRUE) AS archived,
            COUNT(*) FILTER (
                WHERE deleted_at IS NULL AND due_date IS NOT NULL
                    AND due_date < %s AND status != 'done'
            ) AS overdue,
            COUNT(*) FILTER (
                WHERE deleted_at IS NULL AND completed_at >= %s AND completed_at < %s
            ) AS completed_today,
            COUNT(*) FILTER (WHERE deleted_at IS NULL AND status = 'todo') AS status_todo,
            COUNT(*) FILTER (WHERE deleted_at IS NULL AND status = 'in_progress') AS status_in_progress,
            COUNT(*) FILTER (WHERE deleted_at IS NULL AND status = 'done') AS status_done,
            COUNT(*) FILTER (WHERE deleted_at IS NULL AND priority = 'low') AS priority_low,
            COUNT(*) FILTER (WHERE deleted_at IS NULL AND priority = 'medium') AS priority_medium,
            COUNT(*) FILTER (WHERE deleted_at IS NULL AND priority = 'high') AS priority_high
        FROM my_tasks
        WHERE user_id = %s
        """,
        (now, today_start, tomorrow_start, user_id),
    )

    total = row["total"] if row else 0
    done = row["status_done"] if row else 0
    completion_rate = round((done / total) * 100, 2) if total else 0.0

    return {
        "total": total,
        "active": row["active"] if row else 0,
        "archived": row["archived"] if row else 0,
        "overdue": row["overdue"] if row else 0,
        "completed_today": row["completed_today"] if row else 0,
        "completion_rate": completion_rate,
        "by_status": {
            "todo": row["status_todo"] if row else 0,
            "in_progress": row["status_in_progress"] if row else 0,
            "done": row["status_done"] if row else 0,
        },
        "by_priority": {
            "low": row["priority_low"] if row else 0,
            "medium": row["priority_medium"] if row else 0,
            "high": row["priority_high"] if row else 0,
        },
    }


def get_my_tasks_workspace_summary(
    user_id: int,
    upcoming_days: int = 7,
    recent_days: int = 3,
    limit: int = 5,
) -> dict:
    """Compact, AI-assistant-friendly slice of a user's personal tasks: due
    today, overdue, high priority, recently completed, and upcoming (next
    `upcoming_days` days). Excludes archived and soft-deleted tasks.

    Used by the workspace summary (Chat welcome message + LLM context).
    """
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)
    upcoming_limit = now + timedelta(days=upcoming_days)
    recent_limit = now - timedelta(days=recent_days)

    active_clause = "user_id = %s AND deleted_at IS NULL AND archived = FALSE"
    columns = "id, title, priority, due_date, completed_at"

    def fetch(where_extra: str, params: tuple, order_by: str) -> list[dict]:
        return execute_query(
            f"""SELECT {columns} FROM my_tasks
                WHERE {active_clause} AND {where_extra}
                ORDER BY {order_by} LIMIT %s""",
            params + (limit,),
        )

    def count(where_extra: str, params: tuple) -> int:
        row = execute_query_one(
            f"SELECT COUNT(*) AS count FROM my_tasks WHERE {active_clause} AND {where_extra}",
            params,
        )
        return row["count"] if row else 0

    buckets = {
        "due_today": (
            "status != 'done' AND due_date >= %s AND due_date < %s",
            (user_id, today_start, tomorrow_start),
            "due_date ASC",
        ),
        "overdue": (
            "status != 'done' AND due_date IS NOT NULL AND due_date < %s",
            (user_id, now),
            "due_date ASC",
        ),
        "high_priority": (
            "status != 'done' AND priority = 'high'",
            (user_id,),
            "due_date ASC NULLS LAST, created_at DESC",
        ),
        "recently_completed": (
            "status = 'done' AND completed_at >= %s",
            (user_id, recent_limit),
            "completed_at DESC",
        ),
        "upcoming": (
            "status != 'done' AND due_date >= %s AND due_date <= %s",
            (user_id, tomorrow_start, upcoming_limit),
            "due_date ASC",
        ),
    }

    return {
        name: {"count": count(where_extra, params), "items": fetch(where_extra, params, order_by)}
        for name, (where_extra, params, order_by) in buckets.items()
    }
