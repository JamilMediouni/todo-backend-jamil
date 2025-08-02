"""Main function for running the API service."""

import uvicorn
from .app import create_application
from .app.configs import get_settings

app = create_application()
settings = get_settings()

if __name__ == "__main__":
    uvicorn.run("main:app")
