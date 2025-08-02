"""
Module defining SQLAlchemy models for the To-Do application.

This module contains the `Task` and `User` models, which manage tasks and users 
in the database. It uses SQLAlchemy as the ORM and PostgreSQL as the database.

Classes:
    - Task: Model representing a task in the system.
    - User: Model representing a user with assigned tasks.
"""

import uuid
from sqlalchemy import Column, Enum, String, Text, Integer, DateTime, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from todo_backend.app.schemas.user import Role
from ..base import Base


class Task(Base):
    """
    Model representing a task in the To-Do application.

    Attributes:
        - id (UUID): Unique identifier for the task.
        - title (str): Task title (max 255 characters).
        - description (str, optional): Detailed description of the task.
        - status (str): Task status (e.g., "todo", "in_progress", "done").
        - priority (int, optional): Task priority (e.g., 1 = high, 3 = low).
        - due_date (datetime, optional): Task due date.
        - created_at (datetime): Task creation timestamp (auto-generated).
        - user_id (UUID): Identifier of the user assigned to the task.
        - user (User): Relationship to the user who owns the task.
    """

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="todo")
    priority = Column(Integer, nullable=True)
    due_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    user = relationship("User", back_populates="tasks")


class User(Base):
    """
    Model representing a user in the To-Do application.

    Attributes:
        - id (UUID): Unique identifier for the user.
        - role (Role): User role (e.g., `USER`, `ADMIN`).
        - username (str): Unique username.
        - email (str): Unique email address used for authentication.
        - password_hash (str): Hashed user password.
        - created_at (datetime): Account creation timestamp (auto-generated).
        - tasks (List[Task]): List of tasks assigned to the user.
    """

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    role = Column(Enum(Role), default=Role.USER)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)  # Hash du mot de passe
    created_at = Column(DateTime, server_default=func.now())
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")
