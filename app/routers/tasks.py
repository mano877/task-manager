from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth import get_current_user_id
from app.schemas.task import TaskCreate, TaskDeadline, TaskResponse, TaskUpdate
from app.services.task import (
    archive_task,
    create_task,
    delete_task,
    get_archived_tasks,
    get_task_by_id,
    get_user_tasks,
    permanently_delete_task,
    restore_task,
    set_task_deadline,
    update_task,
)

# ── Standalone task router ────────────────────────────────────────────────
router = APIRouter(prefix="/tasks", tags=["Tasks"])

# ── Nested project task router ────────────────────────────────────────────
project_task_router = APIRouter(
    prefix="/projects/{project_id}/tasks",
    tags=["Project Tasks"]
)


# ─────────────────────────────────────────────
#  Standalone Task Endpoints
# ─────────────────────────────────────────────

@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create(data: TaskCreate, user_id: int = Depends(get_current_user_id)):
    """Create a task. project_id is optional and comes from the request body."""
    return create_task(data, user_id)


@router.get("", response_model=list[TaskResponse])
async def list_tasks(
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    user_id: int = Depends(get_current_user_id),
):
    """Get all tasks for the current user, optionally filtered by project."""
    return get_user_tasks(user_id, project_id)


@router.get("/archived", response_model=list[TaskResponse])
async def list_archived(
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    user_id: int = Depends(get_current_user_id),
):
    """Get all archived tasks for the current user, optionally filtered by project."""
    return get_archived_tasks(user_id, project_id)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Get a single task by ID."""
    return get_task_by_id(task_id, user_id)


@router.patch("/{task_id}", response_model=TaskResponse)
async def update(
    task_id: int,
    data: TaskUpdate,
    user_id: int = Depends(get_current_user_id),
):
    """Update a task."""
    return update_task(task_id, data, user_id)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Soft-delete a task. Tasks are never immediately removed — use /permanent to erase for good."""
    delete_task(task_id, user_id)


@router.patch("/{task_id}/archive", response_model=TaskResponse)
async def archive(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Archive a task."""
    return archive_task(task_id, user_id)


@router.patch("/{task_id}/restore", response_model=TaskResponse)
async def restore(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Restore an archived or soft-deleted task back to active."""
    return restore_task(task_id, user_id)


@router.delete("/{task_id}/permanent", status_code=status.HTTP_204_NO_CONTENT)
async def permanent_delete(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Permanently delete a task. This cannot be undone."""
    permanently_delete_task(task_id, user_id)


@router.put("/{task_id}/deadline", response_model=TaskResponse)
async def set_deadline(
    task_id: int,
    data: TaskDeadline,
    user_id: int = Depends(get_current_user_id),
):
    """Set a deadline for a task."""
    return set_task_deadline(task_id, data, user_id)


# ─────────────────────────────────────────────
#  Nested Project Task Endpoints (read-only convenience route — full task
#  CRUD lives on the standalone /tasks routes above to avoid duplicate APIs)
# ─────────────────────────────────────────────

@project_task_router.get("", response_model=list[TaskResponse])
async def list_project_tasks(
    project_id: int,
    user_id: int = Depends(get_current_user_id),
):
    """Get all tasks for a specific project."""
    return get_user_tasks(user_id, project_id)