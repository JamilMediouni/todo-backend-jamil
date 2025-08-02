"""
Module containing FastAPI instance related functions and classes.
"""

import logging.config
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from .configs import get_settings
from .events import startup_handler, shutdown_handler
from .middlewares import log_time
from .version import __version__

from ..app.db.base import Base
from ..app.db.session import engine

from .api.base import base_router
from .api.authentification import authentification_router
from .api.task import task_router
from .api.user import user_router


def create_db_tables():
    """Create all tables in database."""
    Base.metadata.create_all(engine)


def create_application() -> FastAPI:
    """Create a FastAPI instance.

    Returns:
        object of FastAPI: the fastapi application instance.
    """
    settings = get_settings()
    application = FastAPI(
        title=settings.PROJECT_NAME,
        debug=settings.DEBUG,
        version=__version__,
        openapi_url=f"{settings.API_PREFIX}/openapi.json",
    )

    if settings.CORS_ORIGINS:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=settings.CORS_ORIGINS,
            allow_credentials=settings.CORS_CREDENTIALS,
            allow_methods=settings.CORS_METHODS,
            allow_headers=settings.CORS_HEADERS,
        )

    application.include_router(base_router, tags=["Version"])
    application.include_router(authentification_router, tags=["Authentification"])
    application.include_router(user_router, tags=["User"])
    application.include_router(task_router, tags=["Task"])

    application.add_event_handler("startup", startup_handler)
    application.add_event_handler("shutdown", shutdown_handler)

    logging.config.dictConfig(settings.LOGGING_CONFIG)

    application.add_middleware(BaseHTTPMiddleware, dispatch=log_time)

    create_db_tables()

    return application
