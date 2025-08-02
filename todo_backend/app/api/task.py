"""
Endpoints for task management
"""

from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from todo_backend.app.schemas.user import Role
from todo_backend.app.services.authentification_service import svc_authorize_user
from ..configs.base import Settings
from ..schemas.task import TaskCreate, TaskResponse, TaskUpdate
from ..services.task_service import (
    svc_create_task,
    svc_delete_task,
    svc_get_task_by_id,
    svc_list_available_tasks,
    svc_list_user_tasks,
    svc_update_task,
)

base_settings = Settings()

task_router = APIRouter(prefix=base_settings.API_PREFIX)


@task_router.post(
    "/users/{username}/tasks",
    response_model=TaskResponse,
    dependencies=[Depends(svc_authorize_user(Role.USER.value))],
)
def create_task(
    username: str,
    task_create: TaskCreate,
) -> TaskResponse:
    """
    Create a new task for a specific user.

    Args:
        username (str): The username of the user who owns the task.
        task_create (TaskCreate): The task details to be created.

    Returns:
        TaskResponse: The created task details.
    """
    return svc_create_task(task_create, username)


@task_router.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    dependencies=[Depends(svc_authorize_user(Role.USER.value))],
)
def get_task_by_id(
    task_id: UUID,
) -> TaskResponse:
    """
    Retrieve a task by its unique identifier.

    Args:
        task_id (UUID): The unique identifier of the task.

    Returns:
        TaskResponse: The details of the requested task.
    """
    return svc_get_task_by_id(task_id)


@task_router.get(
    "/users/{user_id}/tasks",
    response_model=List[TaskResponse],
    dependencies=[Depends(svc_authorize_user(Role.USER.value))],
)
def get_all_user_tasks(
    user_id: UUID, skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000)
) -> List[TaskResponse]:
    """
    Retrieve all tasks for a specific user with pagination.

    Args:
        user_id (UUID): The unique identifier of the user.
        skip (int, optional): The number of records to skip. Defaults to 0.
        limit (int, optional): The maximum number of tasks to retrieve. Defaults to 100.

    Returns:
        List[TaskResponse]: A list of tasks associated with the user.
    """
    return svc_list_user_tasks(user_id, skip, limit)


@task_router.get(
    "/tasks",
    response_model=List[TaskResponse],
    dependencies=[Depends(svc_authorize_user(Role.ADMIN.value))],
)
def get_all_available_tasks(
    skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000)
) -> List[TaskResponse]:
    """
    Retrieve all createduser with pagination.

    Args:
        skip (int, optional): The number of records to skip. Defaults to 0.
        limit (int, optional): The maximum number of tasks to retrieve. Defaults to 100.

    Returns:
        List[TaskResponse]: A list of tasks associated with the user.
    """
    return svc_list_available_tasks(skip, limit)


@task_router.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    dependencies=[Depends(svc_authorize_user(Role.USER.value))],
)
def update_user_task(task_id: UUID, task_update: TaskUpdate) -> TaskResponse:
    """
    Update an existing task by its unique identifier.

    Args:
        task_id (UUID): The unique identifier of the task.
        task_update (TaskUpdate): The updated task details.

    Returns:
        TaskResponse: The updated task information.
    """
    return svc_update_task(task_id, task_update)


@task_router.delete(
    "/tasks/{task_id}", dependencies=[Depends(svc_authorize_user(Role.USER.value))]
)
def delete_user_task(task_id: UUID) -> None:
    """
    Delete a task by its unique identifier.

    Args:
        task_id (UUID): The unique identifier of the task.

    Returns:
        None: Indicates successful deletion.
    """
    svc_delete_task(task_id)
