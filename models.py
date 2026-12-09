"""
The model classes. Each class maps to one table in recipes.db,
and each attribute maps to one column.
"""

from typing import Optional

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from database import Base


class Type(Base):
    __tablename__ = "types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    # One to many cardinality
    ingredients: Mapped[list["Ingredient"]] = relationship(back_populates="type")

    def __repr__(self):
        return self.name


class Ingredient(Base):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    type_id: Mapped[Optional[int]] = mapped_column(ForeignKey("types.id"))

    # Makes it so recipies keep their ingredients when an ingredient runs out
    in_stock: Mapped[bool] = mapped_column(default=True)

    # Many to one cardinality
    type: Mapped[Optional["Type"]] = relationship(back_populates="ingredients")

    # Many to many cardinality through the RecipeIngredient class. Secondary makes it so ingredients can use the recipe_ingredients table to find the recipes directly
    recipes: Mapped[list["Recipe"]] = relationship(secondary="recipe_ingredients", back_populates="ingredients")

    def __repr__(self):
        return self.name


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)

    # Many to many cardinality through the RecipeIngredient class. Secondary makes it so recipes can use the recipe_ingredients table to find the ingredients directly
    ingredients: Mapped[list["Ingredient"]] = relationship(secondary="recipe_ingredients", back_populates="recipes")

    def __repr__(self):
        # Collect the ingredient names and print them out with the recipe
        names = []
        for ingredient in self.ingredients:
            names.append(ingredient.name)
        return self.name + ": " + ", ".join(names)


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    # Two primary keys since table for many to many cardinality
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id"), primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"), primary_key=True)
