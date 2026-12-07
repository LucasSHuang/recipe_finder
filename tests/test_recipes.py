import pytest
from sqlalchemy import select

import app
from models import Ingredient, Recipe, RecipeIngredient

# Tests for add recipe

# A user should be prompted with which recipe they want to add
def test_user_prompted_for_recipe(monkeypatch, capsys, test_session):
    # Arrange
    # Make add_recipe() save to the test database instead of the real one
    monkeypatch.setattr(app, "session", test_session)
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")

    # What the pretend user types then Enter to finish
    answers = ["pancakes", "eggs", ""]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake input instead of the real input during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.add_recipe()

    # Assert
    # Grab everything printed
    output = capsys.readouterr().out
    # The name they typed was used to add the recipe
    assert "Added pancakes" in output


# A recipe should be saved with the ingredients the user listed
def test_recipe_saved_with_ingredients(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")

    # Act
    app.add_recipe_to_db(test_session, "pancakes", ["eggs", "milk"])

    # Assert
    # Look up the pancakes and check they were saved with both ingredients
    stmt = select(Recipe).where(Recipe.name == "pancakes")
    pancakes = test_session.scalars(stmt).first()
    ingredient_names = []
    for ingredient in pancakes.ingredients:
        ingredient_names.append(ingredient.name)
    assert sorted(ingredient_names) == ["eggs", "milk"]


# User inputted recipes are added to the database
def test_recipe_added_to_database(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")

    # Act
    result = app.add_recipe_to_db(test_session, "pancakes", ["eggs"])

    # Assert
    assert result.name == "pancakes"
    # Pancakes should now be found in the database
    stmt = select(Recipe).where(Recipe.name == "pancakes")
    pancakes = test_session.scalars(stmt).first()
    assert pancakes is not None


# The user's input is case-insensitive so that no duplicate recipes are made
def test_recipe_case_insensitive_no_duplicates(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    app.add_recipe_to_db(test_session, "pancakes", ["eggs"])

    # Act + Assert
    # Same recipe with different capitalization should raise error
    with pytest.raises(app.DuplicateRecipeError):
        app.add_recipe_to_db(test_session, "PANCAKES", ["eggs"])

    # Only one recipe should be saved
    all_recipes = test_session.scalars(select(Recipe)).all()
    assert len(all_recipes) == 1


# The code lets the cook know if a recipe is already added
def test_user_told_if_recipe_already_added(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)
    # Pancakes is already saved before the user tries to add it
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    app.add_recipe_to_db(test_session, "pancakes", ["eggs"])

    # Only types the name since it should stop right after
    answers = ["pancakes"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.add_recipe()

    # Assert
    output = capsys.readouterr().out
    # The user should be told pancakes is already there
    assert "already in your recipes" in output


# A recipe can only use ingredients that are already in the database
def test_recipe_ingredient_must_exist(test_session):
    # Arrange
    # Nothing added, so flour doesn't exist

    # Act + Assert
    with pytest.raises(app.IngredientNotFoundError):
        app.add_recipe_to_db(test_session, "bread", ["flour"])

    # The recipe should not be saved
    all_recipes = test_session.scalars(select(Recipe)).all()
    assert len(all_recipes) == 0


# The code tells the cook if an ingredient doesn't exist and lets them try again
def test_user_told_if_ingredient_doesnt_exist(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")

    # The pretend user tries adding invalid ingredient
    answers = ["pancakes", "flour", "eggs", ""]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.add_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "flour doesn't exist in your ingredients. Try again." in output
    # They got to try again with eggs so recipe still gets added
    assert "Added pancakes" in output


# The same ingredient can't be added to one recipe twice
def test_same_ingredient_not_added_twice(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")

    # Act + Assert
    # Same ingredient with different capitalization should raise  error
    with pytest.raises(app.DuplicateIngredientError):
        app.add_recipe_to_db(test_session, "pancakes", ["eggs", "EGGS"])


# The code tells the cook if an ingredient is already in the recipe
def test_user_told_if_ingredient_already_in_recipe(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")

    # The pretend user types eggs twice, then Enter to finish
    answers = ["omelette", "eggs", "eggs", ""]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.add_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "eggs is already in this recipe. Try again." in output


# A recipe needs at least one ingredient
def test_recipe_needs_an_ingredient(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")

    # The pretend user presses Enter right away, then adds eggs
    answers = ["pancakes", "", "eggs", ""]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.add_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "A recipe needs at least one ingredient." in output
    assert "Added pancakes" in output

# Tests for remove recipe


# A user should be prompted with which recipe they want to remove
def test_user_prompted_for_recipe_to_remove(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    app.add_recipe_to_db(test_session, "pancakes", ["eggs"])

    answers = ["pancakes"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.remove_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "Removed pancakes" in output


# A removed recipe is no longer in the database
def test_recipe_removed_from_database(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    app.add_recipe_to_db(test_session, "pancakes", ["eggs"])

    # Act
    result = app.remove_recipe_from_db(test_session, "pancakes")

    # Assert
    assert result is True
    stmt = select(Recipe).where(Recipe.name == "pancakes")
    result = test_session.scalars(stmt).first()
    assert result is None


# The user's input is case-insensitive when removing a recipe
def test_remove_recipe_case_insensitive(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    app.add_recipe_to_db(test_session, "pancakes", ["eggs"])

    # Act
    app.remove_recipe_from_db(test_session, "  PANCAKES  ")

    # Assert
    all_recipes = test_session.scalars(select(Recipe)).all()
    assert len(all_recipes) == 0


# Removing a recipe only removes that recipe
def test_remove_recipe_leaves_other_recipes(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    app.add_recipe_to_db(test_session, "pancakes", ["eggs"])
    app.add_recipe_to_db(test_session, "omelette", ["eggs"])

    # Act
    app.remove_recipe_from_db(test_session, "pancakes")

    # Assert
    # Omelette should still be saved
    all_recipes = test_session.scalars(select(Recipe)).all()
    assert len(all_recipes) == 1
    assert all_recipes[0].name == "omelette"


# Removing a recipe keeps its ingredients but deletes its links to them
def test_remove_recipe_keeps_ingredients(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")
    app.add_recipe_to_db(test_session, "pancakes", ["eggs", "milk"])

    # Act
    app.remove_recipe_from_db(test_session, "pancakes")

    # Assert
    # Both ingredients are still saved
    all_ingredients = test_session.scalars(select(Ingredient)).all()
    assert len(all_ingredients) == 2
    # No leftover rows in the recipe_ingredients table
    all_links = test_session.scalars(select(RecipeIngredient)).all()
    assert len(all_links) == 0


# Removing a recipe that doesn't exist raises an error
def test_remove_recipe_must_exist(test_session):
    # Arrange
    # Nothing added, so pancakes doesn't exist

    # Act + Assert
    with pytest.raises(app.RecipeNotFoundError):
        app.remove_recipe_from_db(test_session, "pancakes")


# The code tells the cook if the recipe they want to remove doesn't exist
def test_user_told_if_recipe_doesnt_exist(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)

    answers = ["pancakes"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.remove_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "pancakes doesn't exist in your recipes." in output


# The code tells the cook if they enter an empty recipe name
def test_remove_recipe_empty_name(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)

    answers = [""]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.remove_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "Recipe name can't be empty." in output
