from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class WorkspaceTaskItem(BaseModel):
    id: int
    title: str
    priority: str
    due_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class WorkspaceTaskBucket(BaseModel):
    count: int
    items: list[WorkspaceTaskItem]


class WorkspaceMyTasksSummary(BaseModel):
    due_today: WorkspaceTaskBucket
    overdue: WorkspaceTaskBucket
    high_priority: WorkspaceTaskBucket
    recently_completed: WorkspaceTaskBucket
    upcoming: WorkspaceTaskBucket


class WorkspaceProjectItem(BaseModel):
    id: int
    title: str
    pending_tasks: Optional[int] = None
    overdue_tasks: Optional[int] = None
    next_deadline: Optional[datetime] = None

    model_config = {"from_attributes": True}


class WorkspaceProjectBucket(BaseModel):
    count: int
    items: list[WorkspaceProjectItem]


class WorkspaceProjectsSummary(BaseModel):
    active: WorkspaceProjectBucket
    with_overdue_tasks: WorkspaceProjectBucket
    with_upcoming_deadlines: WorkspaceProjectBucket
    recently_updated: WorkspaceProjectBucket


class WorkspaceSummaryResponse(BaseModel):
    generated_at: datetime
    my_tasks: WorkspaceMyTasksSummary
    projects: WorkspaceProjectsSummary
