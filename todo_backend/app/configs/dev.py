"""DEV Environment"""

from pydantic import Field
from .base import Settings


class SettingsDev(Settings):
    DEBUG: bool = True
