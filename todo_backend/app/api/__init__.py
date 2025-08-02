"""The main APIRouter is defined to include all the sub routers from each
module inside the API folder"""

from fastapi import APIRouter
from .base import base_router
from .task import task_router
from .user import user_router

api_router = APIRouter()
api_router.include_router(base_router, tags=["Version"])
api_router.include_router(user_router, tags=["Users"])
api_router.include_router(task_router, tags=["Tasks"])
