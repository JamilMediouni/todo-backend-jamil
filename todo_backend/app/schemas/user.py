"""
This module defines Pydantic schemas for user management.
"""

from enum import StrEnum
from pydantic import UUID4, BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime


class Role(StrEnum):
    """
    Enumeration representing the different roles a user can have.

    Attributes:
        ADMIN (str): Represents an administrator user.
        USER (str): Represents a regular user.
    """

    ADMIN = "ADMIN"
    USER = "USER"


class UserBase(BaseModel):
    """
    Base schema for a user containing common attributes.

    Attributes:
        role (Optional[Role]): The role of the user (ADMIN or USER).
        username (str): The username, between 3 and 14 characters.
        email (EmailStr): The email address of the user.
    """

    role: Optional[Role] = Field(description="user role")
    username: str = Field(description="username", min_length=3, max_length=14)
    email: EmailStr = Field(description="user email")


class UserCreate(UserBase):
    """
    Schema for creating a new user.

    Inherits from `UserBase` and adds a password field.

    Attributes:
        password (str): The user's password, with a minimum length of 6 characters.
    """

    password: str = Field(min_length=6)


class UserUpdate(BaseModel):
    """
    Schema for updating user information.

    All fields are optional, allowing partial updates.

    Attributes:
        role (Optional[Role]): The updated user role (optional).
        email (Optional[EmailStr]): The updated email address (optional).
        password (Optional[str]): The updated password, with a minimum length of 6 characters (optional).
    """

    role: Optional[Role] = Field(default=None, description="user role")
    email: Optional[EmailStr] = Field(default=None, description="user email")
    password: Optional[str] = Field(default=None, min_length=6)


class UserResponse(UserBase):
    """
    Schema for returning user information with additional metadata.

    Attributes:
        id (UUID4): The unique identifier of the user.
        created_at (datetime): The timestamp of when the user was created.
    """

    id: UUID4
    created_at: datetime

    class Config:
        from_attributes = True
