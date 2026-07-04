from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status

from app.database.connection import execute_query, execute_query_one, execute_update
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.utils.cache import cache_clear_pattern
from app.utils.logger import logger


def create_project(data: ProjectCreate, user_id: int) -> dict:
    """Create a new project."""
    project = execute_query_one(
        "INSERT INTO projects (title, description, user_id) VALUES (%s, %s, %s) RETURNING *",
        (data.title, data.description, user_id),
    )
    logger.info(f"Project created: id={project['id']} by user={user_id}")
    cache_clear_pattern(f"projects:user:{user_id}:*")
    return project


def get_user_projects(user_id: int) -> list[dict]:
    """Get all projects for a user."""
    return execute_query(
        "SELECT * FROM projects WHERE user_id = %s ORDER BY created_at DESC",
        (user_id,),
    )


def get_project_by_id(project_id: int, user_id: int) -> dict:
    """Get a single project by ID, ensuring ownership."""
    project = execute_query_one(
        "SELECT * FROM projects WHERE id = %s AND user_id = %s",
        (project_id, user_id),
    )
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    return project


def update_project(project_id: int, data: ProjectUpdate, user_id: int) -> dict:
    """Update a project."""
    # Verify ownership first
    get_project_by_id(project_id, user_id)

    fields = []
    params = []
    if data.title is not None:
        fields.append("title = %s")
        params.append(data.title)
    if data.description is not None:
        fields.append("description = %s")
        params.append(data.description)

    if not fields:
        return get_project_by_id(project_id, user_id)

    fields.append("updated_at = %s")
    params.append(datetime.now(timezone.utc))
    params.extend([project_id, user_id])

    project = execute_query_one(
        f"UPDATE projects SET {', '.join(fields)} WHERE id = %s AND user_id = %s RETURNING *",
        tuple(params),
    )
    logger.info(f"Project updated: id={project_id}")
    cache_clear_pattern(f"projects:user:{user_id}:*")
    return project


def delete_project(project_id: int, user_id: int) -> None:
    """Delete a project and its tasks."""
    get_project_by_id(project_id, user_id)
    execute_update(
        "DELETE FROM projects WHERE id = %s AND user_id = %s",
        (project_id, user_id),
    )
    logger.info(f"Project deleted: id={project_id}")
    cache_clear_pattern(f"projects:user:{user_id}:*")
