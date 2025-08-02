"""
Database query functions for managing users.

This module provides utility functions to perform CRUD operations on users, 
such as creating, retrieving, updating, and deleting user records from the database. 
It also includes functions for password hashing and verification.
"""

from uuid import UUID
from typing import Optional, List
from fastapi import HTTPException, status
from passlib.context import CryptContext
from todo_backend.app.db.models.table_schema import User
from todo_backend.app.db.session import get_db_session
from todo_backend.app.schemas.user import UserCreate, UserUpdate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    """
    Hash the user password

    Returns:
        str: the hashed password
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify that hashed password corresponding to plain password

    Returns:
        bool: boolean to specify if the two password matched
    """
    return pwd_context.verify(plain_password, hashed_password)


def db_get_user_by_id(user_id: UUID) -> Optional[User]:
    """
    Retrieve a user by its ID.

    Args:
        user_id (UUID): The unique identifier of the user.

    Returns:
        Optional[User]: The user instance if found, otherwise None.
    """
    with get_db_session() as db:
        return db.query(User).filter(User.id == user_id).first()


def db_get_user_by_username(username: str) -> Optional[User]:
    """
    Retrieve a user by their username.

    Args:
        username (str): The username of the user.

    Returns:
        Optional[User]: The user instance if found, otherwise None.
    """
    with get_db_session() as db:
        return db.query(User).filter(User.username == username).first()


def db_get_user_by_email(email: str) -> Optional[User]:
    """
    Retrieve a user by their email.

    Args:
        email (str): The email of the user.

    Returns:
        Optional[User]: The user instance if found, otherwise None.
    """
    with get_db_session() as db:
        return db.query(User).filter(User.email == email).first()


def db_create_user(user_create: UserCreate) -> User:
    """
    Create a new user.

    Before creating the user, check if the username or email are already in use.

    Args:
        user_create (UserCreate): The user creation schema containing the username, email, and password.

    Returns:
        User: The newly created user instance.
    """
    with get_db_session() as db:
        if db_get_user_by_username(user_create.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken"
            )
        if db_get_user_by_email(user_create.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Email already taken"
            )

        new_user = User(
            role=user_create.role,
            username=user_create.username,
            email=user_create.email,
            password_hash=get_password_hash(user_create.password),
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user


def db_update_user(user_id: UUID, user_update: UserUpdate) -> User:
    """
    Update an existing user.

    Updates the username, email, and password if provided.

    Args:
        user_id (UUID): The unique identifier of the user to update.
        user_update (UserUpdate): The updated user data.

    Returns:
        User: The updated user instance.

    Raises:
        HTTPException: If the user is not found.
    """
    with get_db_session() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
            )
        update_data = user_update.model_dump(exclude_unset=True)
        if update_data:
            for key, value in update_data.items():
                if key == "password":
                    setattr(user, "password_hash", get_password_hash(value))
                else:
                    setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return user


def db_delete_user(user_id: UUID) -> None:
    """
    Delete a user by their ID.

    Args:
        user_id (UUID): The unique identifier of the user to delete.

    Raises:
        HTTPException: If the user is not found.
    """
    with get_db_session() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
            )
        db.delete(user)
        db.commit()


def db_list_users(skip: int = 0, limit: int = 100) -> List[User]:
    """
    Retrieve a list of users with pagination.

    Args:
        skip (int, optional): The number of records to skip. Defaults to 0.
        limit (int, optional): The maximum number of records to return. Defaults to 100.

    Returns:
        List[User]: A list of user instances.
    """
    with get_db_session() as db:
        return db.query(User).offset(skip).limit(limit).all()
