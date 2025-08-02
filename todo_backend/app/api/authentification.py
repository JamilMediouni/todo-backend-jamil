"""
Endpoints for authentification management
"""

import logging
from fastapi import APIRouter, Depends
from todo_backend.app.schemas.user import Role
from ..configs.base import Settings
from ..schemas.authentification import SigninRequest, TokenResponse, TokenUser
from ..services.authentification_service import (
    svc_authorize_user,
    svc_check_user_signin,
)


base_settings = Settings()

logger = logging.getLogger(base_settings.PROJECT_SLUG)

authentification_router = APIRouter(prefix=base_settings.API_PREFIX)


@authentification_router.post(
    "/sign-in", response_model=TokenResponse, tags=["Authentification"]
)
def authenticate_user(signin_request: SigninRequest) -> TokenResponse:
    """
    Endpoint use to authenticate user

    Args:
        signin_request (SigninRequest): sign in user data (password and username)

    Returns:
        AccessTokenResponse: generated access token
    """
    return svc_check_user_signin(signin_request)


@authentification_router.get("/me", response_model=TokenUser, tags=["Authentification"])
def get_current_user(
    current_user: dict = Depends(svc_authorize_user(Role.ADMIN.value)),
) -> TokenUser:
    """
    Endpoint to get current user

    Args:
        signin_request (SigninRequest): sign in user data (password and username)

    Returns:
        AccessTokenResponse: generated access token
    """
    return current_user
