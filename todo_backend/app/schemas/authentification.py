"""
This module defines Pydantic schemas for authentication requests and responses.
"""

from pydantic import BaseModel, Field
from todo_backend.app.schemas.user import Role


class SigninRequest(BaseModel):
    """
    Schema for user sign-in request.

    Attributes:
        username (str): The username of the user attempting to sign in.
        password (str): The password of the user attempting to sign in.
    """

    username: str
    password: str


class TokenUser(BaseModel):
    """
    Schema representing user data stored in a JWT token.

    Attributes:
        username (str): The username of the authenticated user.
        email (str): The email address of the authenticated user.
        role (Role): The role assigned to the authenticated user.
    """

    username: str
    email: str
    role: Role


class TokenResponse(BaseModel):
    """
    Schema for authentication response.

    Attributes:
        access_token (str): The JWT access token issued to the user.
        token_type (str): The type of token issued (default: "bearer").
    """

    access_token: str = Field(description="generated token")
    token_type: str = Field(default="bearer", description="token type")
