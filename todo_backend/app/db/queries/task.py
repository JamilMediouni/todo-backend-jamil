"""
Database query functions for managing tasks.

This module provides utility functions to perform CRUD operations on tasks, 
such as creating, retrieving, updating, and listing tasks from the database. 
It interacts with the database session and ensures proper handling of transactions.
"""

from uuid import UUID
from typing import Optional, List, Union
from todo_backend.app.db.models.table_schema import Task
from todo_backend.app.db.queries.user import db_get_user_by_username
from todo_backend.app.db.session import get_db_session
from todo_backend.app.schemas.task import TaskCreate, TaskUpdate


def db_create_task(task_create: TaskCreate, username: str) -> Union[Task, None]:
    """
    Create a new task for a given user.

    Args:
        task_create (TaskCreate): The task creation schema.
        user_name (str)): username

    Returns:
        Task: The created task instance.
    """
    with get_db_session() as db:

        user = db_get_user_by_username(username)

        if user:
            user_id = user.id
            new_task = Task(**task_create.model_dump(), user_id=user_id)
            db.add(new_task)
            db.commit()
            db.refresh(new_task)
            return new_task


def db_get_task(task_id: UUID) -> Optional[Task]:
    """
    Retrieve a task by its ID.

    Args:
        task_id (UUID): The ID of the task.

    Returns:
        Optional[Task]: The task instance if found, otherwise None.
    """
    with get_db_session() as db:
        return db.query(Task).filter(Task.id == task_id).first()


def db_list_tasks(skip: int = 0, limit: int = 100) -> List[Task]:
    """
    Retrieve a list of tasks with pagination.

    Args:
        skip (int, optional): The number of records to skip. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 100.

    Returns:
        List[Task]: A list of task instances.
    """
    with get_db_session() as db:
        return db.query(Task).offset(skip).limit(limit).all()


def db_list_user_tasks(user_id: UUID, skip: int = 0, limit: int = 100) -> List[Task]:
    """
    Retrieve tasks associated with a specific user.

    Args:
        user_id (UUID): The ID of the user.
        skip (int, optional): The number of records to skip. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 100.

    Returns:
        List[Task]: A list of task instances belonging to the user.
    """
    with get_db_session() as db:
        return (
            db.query(Task)
            .filter(Task.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )


def db_update_task(task_id: UUID, task_update: TaskUpdate) -> Task:
    """
    Update an existing task.

    Args:
        task_id (UUID): The ID of the task to update.
        task_update (TaskUpdate): The updated task data.

    Returns:
        Task: The updated task instance.
    """
    with get_db_session() as db:

        task = db_get_task(task_id)

        if task:
            task = db.merge(task)
            update_data = task_update.model_dump(exclude_unset=True)
            if update_data:
                for key, value in update_data.items():
                    setattr(task, key, value)

            db.commit()
            db.refresh(task)
        return task


def db_delete_task(task_id: UUID) -> None:
    """
    Delete a task by its ID.

    Args:
        task_id (UUID): The ID of the task to delete.

    Returns:
        None
    """
    with get_db_session() as db:
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            db.delete(task)
            db.commit()
