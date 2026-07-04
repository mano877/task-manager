from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth import get_current_user_id
from app.schemas.task import TaskCreate, TaskDeadline, TaskResponse, TaskUpdate
from app.services.task import (
    create_task,
    delete_task,
    get_task_by_id,
    get_user_tasks,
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
    """Create a standalone task — no project required."""
    return create_task(data, user_id, project_id=None)


@router.get("", response_model=list[TaskResponse])
async def list_tasks(
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    user_id: int = Depends(get_current_user_id),
):
    """Get all tasks for the current user, optionally filtered by project."""
    return get_user_tasks(user_id, project_id)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Get a single task by ID."""
    return get_task_by_id(task_id, user_id)


@router.put("/{task_id}", response_model=TaskResponse)
async def update(
    task_id: int,
    data: TaskUpdate,
    user_id: int = Depends(get_current_user_id),
):
    """Update a task."""
    return update_task(task_id, data, user_id)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Delete a task."""
    delete_task(task_id, user_id)


@router.put("/{task_id}/deadline", response_model=TaskResponse)
async def set_deadline(
    task_id: int,
    data: TaskDeadline,
    user_id: int = Depends(get_current_user_id),
):
    """Set a deadline for a task."""
    return set_task_deadline(task_id, data, user_id)


# ─────────────────────────────────────────────
#  Nested Project Task Endpoints
# ─────────────────────────────────────────────

@project_task_router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_project_task(
    project_id: int,
    data: TaskCreate,
    user_id: int = Depends(get_current_user_id),
):
    """Create a task inside a project — project_id auto-filled from URL."""
    return create_task(data, user_id, project_id=project_id)


@project_task_router.get("", response_model=list[TaskResponse])
async def list_project_tasks(
    project_id: int,
    user_id: int = Depends(get_current_user_id),
):
    """Get all tasks for a specific project."""
    return get_user_tasks(user_id, project_id)


@project_task_router.put("/{task_id}", response_model=TaskResponse)
async def update_project_task(
    project_id: int,
    task_id: int,
    data: TaskUpdate,
    user_id: int = Depends(get_current_user_id),
):
    """Update a task inside a project."""
    return update_task(task_id, data, user_id)


@project_task_router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project_task(
    project_id: int,
    task_id: int,
    user_id: int = Depends(get_current_user_id),
):
    """Delete a task from a project."""
    delete_task(task_id, user_id)


@project_task_router.put("/{task_id}/deadline", response_model=TaskResponse)
async def set_project_task_deadline(
    project_id: int,
    task_id: int,
    data: TaskDeadline,
    user_id: int = Depends(get_current_user_id),
):
    """Set deadline for a task inside a project."""
    return set_task_deadline(task_id, data, user_id)