from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth import get_current_user_id
from app.schemas.my_task import (
    MyTaskCreate,
    MyTaskListResponse,
    MyTaskPriority,
    MyTaskResponse,
    MyTaskSortField,
    MyTaskStats,
    MyTaskStatus,
    MyTaskUpdate,
    SortOrder,
)
from app.services.my_task import (
    archive_my_task,
    create_my_task,
    delete_my_task,
    get_my_task_by_id,
    get_my_task_categories,
    get_my_task_stats,
    get_my_task_tags,
    list_my_tasks,
    permanently_delete_my_task,
    restore_my_task,
    update_my_task,
)

router = APIRouter(prefix="/my-tasks", tags=["My Tasks"])


@router.post("", response_model=MyTaskResponse, status_code=status.HTTP_201_CREATED)
async def create(data: MyTaskCreate, user_id: int = Depends(get_current_user_id)):
    """Create a personal task. Standalone — never associated with a project."""
    return create_my_task(data, user_id)


@router.get("", response_model=MyTaskListResponse)
async def list_tasks(
    q: Optional[str] = Query(None, description="Search in title and description"),
    status_filter: Optional[MyTaskStatus] = Query(None, alias="status"),
    priority: Optional[MyTaskPriority] = Query(None),
    archived: Optional[bool] = Query(None, description="Filter by archived state; omit for both"),
    category: Optional[str] = Query(None),
    tag: Optional[str] = Query(None, description="Only tasks that have this tag"),
    due_before: Optional[datetime] = Query(None),
    due_after: Optional[datetime] = Query(None),
    overdue: Optional[bool] = Query(None, description="Only tasks past due and not done"),
    deleted: bool = Query(False, description="Show the trash (soft-deleted tasks) instead of active ones"),
    sort_by: MyTaskSortField = Query(MyTaskSortField.CREATED_AT),
    sort_order: SortOrder = Query(SortOrder.DESC),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: int = Depends(get_current_user_id),
):
    """List personal tasks with search, filtering, sorting and pagination."""
    items, total = list_my_tasks(
        user_id,
        search=q,
        task_status=status_filter,
        priority=priority,
        archived=archived,
        category=category,
        tag=tag,
        due_before=due_before,
        due_after=due_after,
        overdue=overdue,
        deleted=deleted,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    total_pages = (total + page_size - 1) // page_size if total else 0
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


@router.get("/stats", response_model=MyTaskStats)
async def stats(user_id: int = Depends(get_current_user_id)):
    """Dashboard statistics for the current user's personal tasks."""
    return get_my_task_stats(user_id)


@router.get("/categories", response_model=list[str])
async def list_categories(user_id: int = Depends(get_current_user_id)):
    """Distinct categories in use across the current user's personal tasks."""
    return get_my_task_categories(user_id)


@router.get("/tags", response_model=list[str])
async def list_tags(user_id: int = Depends(get_current_user_id)):
    """Distinct tags in use across the current user's personal tasks."""
    return get_my_task_tags(user_id)


@router.get("/{task_id}", response_model=MyTaskResponse)
async def get_task(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Get a single personal task by ID."""
    return get_my_task_by_id(task_id, user_id)


@router.patch("/{task_id}", response_model=MyTaskResponse)
async def update(
    task_id: int,
    data: MyTaskUpdate,
    user_id: int = Depends(get_current_user_id),
):
    """Update a personal task."""
    return update_my_task(task_id, data, user_id)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Soft-delete a personal task. Tasks are never immediately removed — use /permanent to erase for good."""
    delete_my_task(task_id, user_id)


@router.patch("/{task_id}/archive", response_model=MyTaskResponse)
async def archive(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Archive a personal task."""
    return archive_my_task(task_id, user_id)


@router.patch("/{task_id}/restore", response_model=MyTaskResponse)
async def restore(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Restore an archived or soft-deleted personal task back to active."""
    return restore_my_task(task_id, user_id)


@router.delete("/{task_id}/permanent", status_code=status.HTTP_204_NO_CONTENT)
async def permanent_delete(task_id: int, user_id: int = Depends(get_current_user_id)):
    """Permanently delete a personal task. This cannot be undone."""
    permanently_delete_my_task(task_id, user_id)
