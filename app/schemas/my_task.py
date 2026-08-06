from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.schemas.validators import strip_optional_title, strip_title


class MyTaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class MyTaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class MyTaskSortField(str, Enum):
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"
    DUE_DATE = "due_date"
    PRIORITY = "priority"
    STATUS = "status"
    TITLE = "title"


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"


def _ensure_aware(v: Optional[datetime]) -> Optional[datetime]:
    if v is not None and v.tzinfo is None:
        return v.replace(tzinfo=timezone.utc)
    return v


def _normalize_tags(tags: list[str]) -> list[str]:
    """Trim, drop empties, and dedupe while preserving order."""
    seen: set[str] = set()
    normalized = []
    for tag in tags:
        cleaned = tag.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            normalized.append(cleaned)
    return normalized


class MyTaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = ""
    status: MyTaskStatus = MyTaskStatus.TODO
    priority: MyTaskPriority = MyTaskPriority.MEDIUM
    due_date: Optional[datetime] = None
    category: Optional[str] = Field(None, max_length=100)
    tags: list[str] = Field(default_factory=list)

    @field_validator("due_date")
    @classmethod
    def _validate_due_date(cls, v: Optional[datetime]) -> Optional[datetime]:
        return _ensure_aware(v)

    @field_validator("tags")
    @classmethod
    def _validate_tags(cls, v: list[str]) -> list[str]:
        return _normalize_tags(v)

    _strip_title = field_validator("title")(strip_title)


class MyTaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[MyTaskStatus] = None
    priority: Optional[MyTaskPriority] = None
    due_date: Optional[datetime] = None
    category: Optional[str] = Field(None, max_length=100)
    tags: Optional[list[str]] = None

    @field_validator("due_date")
    @classmethod
    def _validate_due_date(cls, v: Optional[datetime]) -> Optional[datetime]:
        return _ensure_aware(v)

    @field_validator("tags")
    @classmethod
    def _validate_tags(cls, v: Optional[list[str]]) -> Optional[list[str]]:
        return _normalize_tags(v) if v is not None else v

    _strip_title = field_validator("title")(strip_optional_title)


class MyTaskResponse(BaseModel):
    id: int
    title: str
    description: str
    status: MyTaskStatus
    priority: MyTaskPriority
    due_date: Optional[datetime] = None
    category: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    archived: bool
    completed_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MyTaskListResponse(BaseModel):
    items: list[MyTaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class MyTaskStatusCounts(BaseModel):
    todo: int
    in_progress: int
    done: int


class MyTaskPriorityCounts(BaseModel):
    low: int
    medium: int
    high: int


class MyTaskStats(BaseModel):
    total: int
    active: int
    archived: int
    overdue: int
    completed_today: int
    completion_rate: float
    by_status: MyTaskStatusCounts
    by_priority: MyTaskPriorityCounts
