"""
Base SQLAlchemy model class.

This module defines the base class for all SQLAlchemy models, providing 
common functionality such as automatic table name generation and object 
serialization.
"""

from typing import Any
from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy import inspect


@as_declarative()
class Base:
    """
    Base class for all SQLAlchemy models.

    Provides common functionality such as automatic table name generation
    and a method for serializing model instances to dictionaries.
    """

    id: Any
    __name__: str

    @declared_attr
    def __tablename__(cls) -> str:
        """Generate the table name automatically based on the class name.

        Returns:
            str: The generated table name in lowercase.
        """
        return cls.__name__.lower()

    def _asdict(self):
        """Convert the model instance into a dictionary.

        Returns:
            dict: A dictionary containing the model's column attributes and their values.
        """
        return {c.key: getattr(self, c.key) for c in inspect(self).mapper.column_attrs}
