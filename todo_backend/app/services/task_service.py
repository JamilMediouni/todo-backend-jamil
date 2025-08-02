"""
This module provides service functions for managing tasks, including creation, updating, deletion, and retrieval operations.
"""

import logging
from uuid import UUID
from typing import List, Optional
from fastapi import HTTPException, status
from todo_backend.app.configs.base import Settings
from todo_backend.app.db.queries.task import (
    db_create_task,
    db_delete_task,
    db_get_task,
    db_list_tasks,
    db_update_task,
    db_list_user_tasks,
)
from todo_backend.app.db.queries.user import db_get_user_by_username
from todo_backend.app.schemas.task import TaskCreate, TaskResponse, TaskUpdate

base_settings = Settings()
logger = logging.getLogger(base_settings.PROJECT_SLUG)


def svc_create_task(task_create: TaskCreate, username: str) -> TaskResponse:
    """
    Create a new task for a given user.

    Args:
        task_create (TaskCreate): The task creation schema.
        username (str): The username associated with the task.

    Returns:
        Task: The created task instance.
    """
    logger.info("Attempting to create task for user: %s ", username)

    user = db_get_user_by_username(username)
    if not user:
        logger.error("User with username '%s' not found.", username)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Username not found"
        )

    try:
        new_task = db_create_task(task_create, user.username)
        logger.info(
            "Task created successfully for user '%s' with task ID '%s'",
            username,
            new_task.id,
        )
        return TaskResponse.model_validate(new_task)
    except Exception as e:
        logger.error("Error creating task for user %s: {%s}", username, str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Task creation failed",
        ) from e


def svc_get_task_by_id(task_id: UUID) -> Optional[TaskResponse]:
    """
    Retrieve a task by its ID.

    Args:
        task_id (UUID): The ID of the task.

    Returns:
        Optional[Task]: The task instance if found, otherwise None.
    """
    logger.info("Fetching task with ID %s", task_id)

    task = db_get_task(task_id)
    if task:
        logger.info("Task with ID %s found", task_id)
        return TaskResponse.model_validate(task)
    else:
        logger.warning("Task with ID %s not found", task_id)
    return task


def svc_list_available_tasks(
    skip: int = 0, limit: int = 100
) -> Optional[List[TaskResponse]]:
    """
    Retrieve a paginated list of all available tasks

    Args:
        skip (int, optional): The number of records to skip for pagination. Defaults to 0.
        limit (int, optional): The maximum number of tasks to retrieve. Defaults to 100.

    Returns:
        Optional[List[TaskResponse]]: A list of tasks belonging to the user, or None if an error occurs.
    """
    logger.info("Fetching all tasks for")
    try:
        users_tasks = db_list_tasks(skip, limit)
        return [TaskResponse.model_validate(item) for item in users_tasks]
    except Exception as e:
        logger.error(
            "Error occured while trying to fetch all available tasks : %s",
            str(e),
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Fetch tasks failed",
        ) from e


def svc_list_user_tasks(
    user_id: UUID, skip: int = 0, limit: int = 100
) -> Optional[List[TaskResponse]]:
    """
    Retrieve a paginated list of tasks for a specific user.

    Args:
        user_id (UUID): The unique identifier of the user whose tasks are to be retrieved.
        skip (int, optional): The number of records to skip for pagination. Defaults to 0.
        limit (int, optional): The maximum number of tasks to retrieve. Defaults to 100.

    Returns:
        Optional[List[TaskResponse]]: A list of tasks belonging to the user, or None if an error occurs.
    """
    logger.info("Fetching all tasks for user with id %s", user_id)
    try:
        users_tasks = db_list_user_tasks(user_id, skip, limit)
        return [TaskResponse.model_validate(item) for item in users_tasks]
    except Exception as e:
        logger.error(
            "Error occured while trying to fetch tasks of user_id %s : %s",
            user_id,
            str(e),
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Task deletion failed",
        ) from e


def svc_delete_task(task_id: UUID):
    """
    Deletes a task by its unique identifier.

    Args:
        task_id (UUID): The unique identifier of the task to delete.
    """
    logger.info("Attempting to delete task with ID : %s", task_id)

    try:
        id = db_get_task(task_id)
        if id:
            db_delete_task(task_id)
            logger.info("Task with ID %s sucessfully deleted", task_id)
        else:
            logger.info("Task with ID %s doesn't exist")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with ID {task_id} not found",
            )
    except Exception as e:
        logger.error("Error while deleting task with id %s: %s", task_id, str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Task deletion failed",
        ) from e


def svc_update_task(task_id: UUID, task_update: TaskUpdate) -> Optional[TaskResponse]:
    """
    Updates an existing task with the provided data.

    Args:
        task_id (UUID): The unique identifier of the task to update.
        task_update (TaskUpdate): The updated task data.

    Returns:
        Optional[Task]: The updated task instance if successful, otherwise None.
    """
    logger.info("Attempting to update task with ID : %s ", task_id)
    task = db_get_task(task_id)
    if task:
        try:
            task = db_update_task(task_id, task_update)
            logger.info("Task with ID %s successfuly updated", task_id)
            return TaskResponse.model_validate(task)
        except Exception as e:
            logger.error("Error while updating task with id %s : %s ", task_id, str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Task update failed",
            ) from e
    else:
        logger.warning("Task with ID %s not found", task_id)
    return task
