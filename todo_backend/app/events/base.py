"""
Define the start up events and shut down events.

Please be aware that you can define multiple events and add them to the FastAPI
instance, and the adding order decides the executing order.
"""

import logging
from todo_backend.app.configs import get_settings
from todo_backend.app.db.session import get_db_session

settings = get_settings()
logger = logging.getLogger(settings.PROJECT_SLUG)


async def startup_handler() -> None:
    """
    Dummy startup event, it will be executed before the app is ready, such
    as loading ml model, creating superuser in DB etc.
    """
    logger.info("Starting up ...")


async def shutdown_handler() -> None:
    """
    Executed before the application shuts down.

    This function ensures proper cleanup of resources such as closing
    database connections and removing temporary files.
    """
    logger.info("Shutting down ...")

    db_session = get_db_session()
    if db_session:
        db_session.close()
        logger.info("Database connection closed.")
