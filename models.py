"""
The model classes. Each class maps to one table in recipes.db,
and each attribute maps to one column.
"""

from typing import Optional

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from database import Base


class Type(Base):
    pass

    def __repr__(self):
            pass


class Ingredient(Base):
    pass

    def __repr__(self):
            pass


class Recipe(Base):
    __tablename__ = "recipes"

    def __repr__(self):
        pass


class RecipeIngredient(Base):
    pass
