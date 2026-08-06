from datetime import datetime, timezone
from pydantic import field_validator
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.validators import strip_optional_title, strip_title


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    completed: bool = False
    deadline: Optional[datetime] = None
    description: str = ""
    project_id: Optional[int] = None

    _strip_title = field_validator("title")(strip_title)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    completed: Optional[bool] = None

    _strip_title = field_validator("title")(strip_optional_title)


class TaskDeadline(BaseModel):
    deadline: datetime
    @field_validator("deadline")
    @classmethod
    def ensure_aware(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    completed_at: Optional[datetime] = None
    deadline: Optional[datetime] = None
    project_id: Optional[int] = None
    archived: bool
    deleted_at: Optional[datetime] = None
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}