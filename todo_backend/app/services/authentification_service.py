"""
This module provides authentication and authorization services for the application.
"""

from datetime import timezone
from datetime import datetime, timedelta
import logging
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from passlib.context import CryptContext
from todo_backend.app.configs.base import Settings
from todo_backend.app.db.queries.user import db_get_user_by_username
from todo_backend.app.schemas.authentification import (
    SigninRequest,
    TokenResponse,
    TokenUser,
)
from todo_backend.app.schemas.user import Role

security = HTTPBearer()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

base_settings = Settings()

logger = logging.getLogger(base_settings.PROJECT_SLUG)


def svc_get_password_hash(password: str) -> str:
    """
    Hash the user password

    Returns:
        str: the hashed password
    """
    return pwd_context.hash(password)


def svc_verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify that hashed password corresponding to plain password

    Returns:
        bool: boolean to specify if the two password matched
    """
    return pwd_context.verify(plain_password, hashed_password)


def svc_create_jwt_token(data: TokenUser) -> str:
    """
    Generate a JWT token containing user information.
    The token includes an expiration time set based on the application settings.

    Args:
        data (TokenUser): The user data to encode in the token.

    Returns:
        str: A JWT access token.
    """
    to_encode = data.model_dump()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=base_settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        base_settings.SECRET_KEY,
        algorithm=base_settings.JWT_ENCODE_ALGORITHM,
    )


def svc_check_user_signin(signin_request: SigninRequest) -> TokenResponse:
    """
    Authenticate a user and generate an access token if credentials are valid.

    Args:
        signin_request (SigninRequest): The user's sign-in credentials (username and password).

    Returns:
        TokenResponse: A response containing the generated access token.

    Raises:
        HTTPException: If the username or password is incorrect.
    """
    user = db_get_user_by_username(signin_request.username)
    if user and pwd_context.verify(signin_request.password, user.password_hash):
        data = TokenUser(username=user.username, role=user.role, email=user.email)
        access_token = svc_create_jwt_token(data)

        logger.info("user %s successfully connected", user.username)
        return TokenResponse(access_token=access_token)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Wrong username or password"
    )


def svc_authenticate_user(
    token: str = Depends(security),
) -> TokenUser:
    """
    Decode a JWT token and retrieve the authenticated user information.

    Args:
        token (str): The JWT token provided by the client.

    Returns:
        TokenUser: The authenticated user's details.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token.credentials.strip().replace('"', ""),
            base_settings.SECRET_KEY,
            algorithms=[base_settings.JWT_ENCODE_ALGORITHM],
        )

        username = payload.get("username")

        if username is None:
            raise credentials_exception

    except Exception as e:
        raise credentials_exception from e

    user = db_get_user_by_username(username)

    if not user:
        raise credentials_exception
    else:
        return TokenUser(
            username=payload.get("username"),
            email=payload.get("email"),
            role=payload.get("role"),
        )


def svc_authorize_user(required_role: str):
    """
    Dependency function to authorize a user based on their role.

    Args:
        required_role (str): The required role for accessing the resource.

    Returns:
        Callable: A dependency function that validates the user's role.

    Raises:
        HTTPException: If the user does not have the required permissions.
    """
    try:

        def dependency(user: TokenUser = Depends(svc_authenticate_user)):
            if user.role.value == required_role or user.role == Role.ADMIN:
                return user
            else:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Forbidden: Insufficient permissions",
                )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Insufficient permissions",
        ) from e
    return dependency
