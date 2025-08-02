"""
This module provides service functions for managing users, including creation, updating, deletion, and retrieval operations.
"""

import logging
from typing import List, Optional
from fastapi import HTTPException, status
from todo_backend.app.configs.base import Settings
from todo_backend.app.db.queries.user import (
    db_create_user,
    db_delete_user,
    db_get_user_by_username,
    db_get_user_by_email,
    db_list_users,
    db_update_user,
)
from todo_backend.app.schemas.user import UserCreate, UserResponse, UserUpdate

base_settings = Settings()
logger = logging.getLogger(base_settings.PROJECT_SLUG)


def svc_create_user(user_create: UserCreate) -> UserResponse:
    """
    Create a new user in the system.

    This function checks if the provided username or email is already taken.
    If both are available, it proceeds with user creation.

    Args:
        user_create (UserCreate): The user creation schema containing username, email, and password.

    Returns:
        User: The newly created user instance.
    """
    logger.info("Attempting to create a new user: %s", user_create.username)

    if db_get_user_by_username(user_create.username):
        logger.error("Username '%s' is already taken", user_create.username)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{user_create.username}' is already taken",
        )

    if db_get_user_by_email(user_create.email):
        logger.error("Email '%s' is already taken", user_create.email)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email '{user_create.email}' is already taken",
        )

    try:
        user = db_create_user(user_create)
        logger.info(
            "User successfully created: username='%s', email='%s'",
            user_create.username,
            user_create.email,
        )
        return UserResponse.model_validate(user)
    except Exception as e:
        logger.error(
            "Error occurred while creating user '%s': %s", user_create.username, str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User creation failed",
        ) from e


def svc_update_user(user_create: UserUpdate, username: str) -> UserResponse:
    """
    Update an existing user's information.

    This function retrieves a user by their username and updates their details
    if the user exists. If the user is not found, a warning is logged.

    Args:
        user_create (UserCreate): The updated user data.

    Returns:
        UserResponse: The updated user instance.
    """
    user = db_get_user_by_username(username)

    if not user:
        logger.warning("User with username '%s' does not exist", username)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with username '{username}' does not exist",
        )

    try:
        output_user = db_update_user(user.id, user_create)
        logger.info(
            "User with username '%s' has been successfully updated",
            username,
        )
        return UserResponse.model_validate(output_user)
    except Exception as e:
        logger.error(
            "Error while updating user '%s': %s",
            username,
            str(e),
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User update failed",
        ) from e


def svc_delete_user(username: str) -> None:
    """
    Delete a user by their username.

    This function retrieves a user by their username and deletes them if they exist.
    If the user does not exist, a warning is logged and an HTTP 404 error is raised.

    Args:
        username (str): The username of the user to delete.

    Raises:
        HTTPException: If the user is not found or if an error occurs during deletion.
    """
    user = db_get_user_by_username(username)

    if not user:
        logger.warning("User with username '%s' not found", username)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with username '{username}' not found",
        )

    try:
        db_delete_user(user.id)
        logger.info("User with username '%s' has been successfully deleted", username)
    except Exception as e:
        logger.error("Error occurred while deleting user '%s': %s", username, str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User deletion failed",
        ) from e


def svc_get_all_users(skip: int = 0, limit: int = 100) -> Optional[List[UserResponse]]:
    """
    Retrieve a list of all users with pagination.

    Args:
        skip (int, optional): The number of users to skip (default is 0).
        limit (int, optional): The maximum number of users to return (default is 100).

    Returns:
        Optional[List[UserResponse]]: A list of users or None if an error occurs.
    """
    try:
        users = [
            UserResponse.model_validate(item) for item in db_list_users(skip, limit)
        ]
        logger.info("Fetched all users successfully (skip: %d, limit: %d)", skip, limit)
        return users
    except Exception as e:
        logger.error("Error occurred while fetching all users: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while retrieving users.",
        ) from e


def svc_get_user_by_username(username: str) -> Optional[UserResponse]:
    """
    Retrieve user using username

    Args:
        username (str): username

    Returns:
        Optional[UserResponse]: the user features
    """
    try:
        user = db_get_user_by_username(username)
        return UserResponse.model_validate(user)
    except Exception as e:
        logger.error("Error occurred while fetching: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while retrieving users.",
        ) from e
