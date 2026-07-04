from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    completed: bool = False
    deadline: Optional[datetime] = None
    description: str = ""


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    completed: Optional[bool] = None


class TaskDeadline(BaseModel):
    deadline: datetime


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    deadline: Optional[datetime] = None
    project_id: Optional[int] = None
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}