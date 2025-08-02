"""
Endpoints for user management
"""

from typing import List
import logging
from fastapi import APIRouter, Depends
from todo_backend.app.services.authentification_service import (
    svc_authorize_user,
)
from ..configs.base import Settings
from ..schemas.user import Role, UserCreate, UserUpdate, UserResponse
from ..services.user_service import (
    svc_create_user,
    svc_get_user_by_username,
    svc_update_user,
    svc_delete_user,
    svc_get_all_users,
)

base_settings = Settings()

user_router = APIRouter(prefix=base_settings.API_PREFIX)

base_settings = Settings()
logger = logging.getLogger(base_settings.PROJECT_SLUG)


@user_router.post("/users", response_model=UserResponse)
def create_new_user(user_create: UserCreate) -> UserResponse:
    """
    Endpoint to create a new user.

    Args:
        user_create (UserCreate): The user creation schema containing username, email, and password.

    Returns:
        UserResponse: The created user data.
    """
    return svc_create_user(user_create)


@user_router.put(
    "/users/{username}",
    response_model=UserResponse,
    dependencies=[Depends(svc_authorize_user(Role.USER.value))],
)
def update_user(username: str, user_update: UserUpdate) -> UserResponse:
    """
    Endpoint to update an existing user's information.

    Args:
        username (str): The username of the user to update.
        user_update (UserUpdate): The updated user data.

    Returns:
        UserResponse: The updated user data.
    """
    return svc_update_user(user_update, username)


@user_router.delete(
    "/users/{username}", dependencies=[Depends(svc_authorize_user(Role.USER.value))]
)
def delete_user(username: str) -> None:
    """
    Endpoint to delete a user by their username.

    Args:
        username (str): The username of the user to delete.
    """
    svc_delete_user(username)


@user_router.get(
    "/users",
    response_model=List[UserResponse],
    dependencies=[Depends(svc_authorize_user(Role.ADMIN.value))],
)
def get_all_users(skip: int = 0, limit: int = 100) -> List[UserResponse]:
    """
    Endpoint to retrieve a list of all users with pagination.

    Args:
        skip (int): The number of users to skip (default is 0).
        limit (int): The number of users to return (default is 100).

    Returns:
        List[UserResponse]: A list of users.
    """
    return svc_get_all_users(skip, limit)


@user_router.get(
    "/users/{username}",
    response_model=UserResponse,
    dependencies=[Depends(svc_authorize_user(Role.USER.value))],
)
def get_user_by_username(username: str) -> UserResponse:
    """
    Endpoint to retrieve a user features

    Args:
        username (str): userneame

    Returns:
        UserResponse: user features
    """
    return svc_get_user_by_username(username)
