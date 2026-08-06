from fastapi import APIRouter, Depends, status

from app.middleware.auth import get_current_user_id
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.services.project import (
    create_project,
    delete_project,
    get_project_by_id,
    get_user_projects,
    update_project,
)

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create(data: ProjectCreate, user_id: int = Depends(get_current_user_id)):
    """Create a new project."""
    return create_project(data, user_id)


@router.get("", response_model=list[ProjectResponse])
async def list_projects(user_id: int = Depends(get_current_user_id)):
    """Get all projects for the current user."""
    return get_user_projects(user_id)


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, user_id: int = Depends(get_current_user_id)):
    """Get a single project by ID."""
    return get_project_by_id(project_id, user_id)


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update(
    project_id: int,
    data: ProjectUpdate,
    user_id: int = Depends(get_current_user_id),
):
    """Update a project."""
    return update_project(project_id, data, user_id)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(project_id: int, user_id: int = Depends(get_current_user_id)):
    """Delete a project and its tasks."""
    delete_project(project_id, user_id)
