"""
This module defines Pydantic schemas for task management.
"""

from typing import Optional
from datetime import datetime
from pydantic import UUID4, BaseModel, Field, model_serializer


class TaskBase(BaseModel):
    """
    Base schema for a task containing common attributes.

    Attributes:
        title (str): The title of the task (1 to 255 characters).
        description (Optional[str]): A brief description of the task (optional).
        status (str): The current status of the task ('todo', 'in_progress', 'done').
        priority (Optional[int]): The priority of the task (1 to 5, optional).
        due_date (Optional[datetime]): The due date of the task in ISO format (optional).
    """

    title: str = Field(
        ..., min_length=1, max_length=255, description="The title of the task."
    )
    description: Optional[str] = Field(
        None, description="A brief description of the task."
    )
    status: str = Field(
        default="todo",
        pattern="^(todo|in_progress|done)$",
        description="The current status of the task. Can be 'todo', 'in_progress', or 'done'.",
    )
    priority: Optional[int] = Field(
        None, ge=1, le=5, description="The priority of the task, ranging from 1 to 5."
    )
    due_date: Optional[datetime] = Field(
        None, description="The due date of the task in ISO format (optional)."
    )


class TaskCreate(TaskBase):
    """
    Schema for creating a new task. Inherits from `TaskBase`.

    This schema does not introduce additional fields but serves to differentiate
    between creation and update operations.
    """

    pass


class TaskUpdate(BaseModel):
    """
    Schema for updating an existing task.

    All fields are optional, allowing partial updates.

    Attributes:
        title (Optional[str]): The updated title of the task (optional).
        description (Optional[str]): The updated description of the task (optional).
        status (Optional[str]): The updated status of the task (optional).
        priority (Optional[int]): The updated priority of the task (1 to 5, optional).
        due_date (Optional[datetime]): The updated due date of the task in ISO format (optional).
    """

    title: Optional[str] = Field(
        None, description="The updated title of the task (optional)."
    )
    description: Optional[str] = Field(
        None, description="The updated description of the task (optional)."
    )
    status: Optional[str] = Field(
        None, description="The updated status of the task (optional)."
    )
    priority: Optional[int] = Field(
        None, ge=1, le=5, description="The updated priority of the task (optional)."
    )
    due_date: Optional[datetime] = Field(
        None, description="The updated due date of the task in ISO format (optional)."
    )


class TaskResponse(TaskBase):
    """
    Schema for returning a task response with additional metadata.

    Attributes:
        id (UUID4): The unique identifier of the task.
        created_at (Optional[datetime]): The timestamp when the task was created.
    """

    id: UUID4
    created_at: Optional[datetime]

    class Config:
        from_attributes = True

    @model_serializer(mode="wrap")
    def serialize(self, handler):
        """
        Custom serialization method to format date fields.

        Converts `due_date` and `created_at` to a readable string format (`YYYY-MM-DD HH:MM`).
        """
        data = handler(self)
        if self.due_date:
            data["due_date"] = self.due_date.strftime("%Y-%m-%d")
        data["created_at"] = self.created_at.strftime("%Y-%m-%d")
        return data
