import pytest
from sqlalchemy import select

import app
from models import Ingredient, Recipe, RecipeIngredient

# Shared starting data for recipe tests

# Eggs in stock with no recipes yet
@pytest.fixture
def eggs_session(test_session):
    app.add_ingredient_to_db(test_session, "eggs", "dairy and eggs")
    return test_session


# Eggs plus an omelette recipe that uses them
@pytest.fixture
def omelette_session(eggs_session):
    app.add_recipe_to_db(eggs_session, "omelette", ["eggs"])
    return eggs_session


# Eggs and milk with pancakes and an omelette 
@pytest.fixture
def breakfast_session(omelette_session):
    app.add_ingredient_to_db(omelette_session, "milk", "dairy and eggs")
    app.add_recipe_to_db(omelette_session, "pancakes", ["eggs", "milk"])
    return omelette_session


# Tests for add recipe

# A user should be prompted with which recipe they want to add
def test_user_prompted_for_recipe(monkeypatch, capsys, eggs_session):
    # Arrange
    # Make add_recipe() save to the test database instead of the real one
    monkeypatch.setattr(app, "session", eggs_session)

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
def test_recipe_saved_with_ingredients(eggs_session):
    # Arrange
    app.add_ingredient_to_db(eggs_session, "milk", "dairy and eggs")

    # Act
    app.add_recipe_to_db(eggs_session, "pancakes", ["eggs", "milk"])

    # Assert
    # Look up the pancakes and check they were saved with both ingredients
    stmt = select(Recipe).where(Recipe.name == "pancakes")
    pancakes = eggs_session.scalars(stmt).first()
    ingredient_names = []
    for ingredient in pancakes.ingredients:
        ingredient_names.append(ingredient.name)
    assert sorted(ingredient_names) == ["eggs", "milk"]


# User inputted recipes are added to the database
def test_recipe_added_to_database(eggs_session):
    # Arrange
    # From the fixture: eggs is already in stock

    # Act
    result = app.add_recipe_to_db(eggs_session, "pancakes", ["eggs"])

    # Assert
    assert result.name == "pancakes"
    # Pancakes should now be found in the database
    stmt = select(Recipe).where(Recipe.name == "pancakes")
    pancakes = eggs_session.scalars(stmt).first()
    assert pancakes is not None


# The user's input is case-insensitive so that no duplicate recipes are made
def test_recipe_case_insensitive_no_duplicates(omelette_session):
    # Arrange
    # From the fixture: eggs and an omelette recipe are already saved

    # Act + Assert
    # Same recipe with different capitalization should raise error
    with pytest.raises(app.DuplicateRecipeError):
        app.add_recipe_to_db(omelette_session, "OMELETTE", ["eggs"])

    # Only one recipe should be saved
    all_recipes = omelette_session.scalars(select(Recipe)).all()
    assert len(all_recipes) == 1


# The code lets the cook know if a recipe is already added
def test_user_told_if_recipe_already_added(monkeypatch, capsys, omelette_session):
    # Arrange
    monkeypatch.setattr(app, "session", omelette_session)
    # Omelette is already saved before the user tries to add it

    # Only types the name since it should stop right after
    answers = ["omelette"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.add_recipe()

    # Assert
    output = capsys.readouterr().out
    # The user should be told omelette is already there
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
def test_user_told_if_ingredient_doesnt_exist(monkeypatch, capsys, eggs_session):
    # Arrange
    monkeypatch.setattr(app, "session", eggs_session)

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
def test_same_ingredient_not_added_twice(eggs_session):
    # Arrange
    # From the fixture: eggs is already in stock

    # Act + Assert
    # Same ingredient with different capitalization should raise  error
    with pytest.raises(app.DuplicateIngredientError):
        app.add_recipe_to_db(eggs_session, "pancakes", ["eggs", "EGGS"])


# The code tells the cook if an ingredient is already in the recipe
def test_user_told_if_ingredient_already_in_recipe(monkeypatch, capsys, eggs_session):
    # Arrange
    monkeypatch.setattr(app, "session", eggs_session)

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
def test_recipe_needs_an_ingredient(monkeypatch, capsys, eggs_session):
    # Arrange
    monkeypatch.setattr(app, "session", eggs_session)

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
def test_user_prompted_for_recipe_to_remove(monkeypatch, capsys, omelette_session):
    # Arrange
    monkeypatch.setattr(app, "session", omelette_session)

    answers = ["omelette"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.remove_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "Removed omelette" in output


# A removed recipe is no longer in the database
def test_recipe_removed_from_database(omelette_session):
    # Arrange
    # From the fixture: eggs and an omelette recipe are already saved

    # Act
    result = app.remove_recipe_from_db(omelette_session, "omelette")

    # Assert
    assert result is True
    stmt = select(Recipe).where(Recipe.name == "omelette")
    result = omelette_session.scalars(stmt).first()
    assert result is None


# The user's input is case-insensitive when removing a recipe
def test_remove_recipe_case_insensitive(omelette_session):
    # Arrange
    # From the fixture: eggs and an omelette recipe are already saved

    # Act
    app.remove_recipe_from_db(omelette_session, "  OMELETTE  ")

    # Assert
    all_recipes = omelette_session.scalars(select(Recipe)).all()
    assert len(all_recipes) == 0


# Removing a recipe only removes that recipe
def test_remove_recipe_leaves_other_recipes(breakfast_session):
    # Arrange
    # From the fixture: eggs, milk, an omelette and pancakes are already saved

    # Act
    app.remove_recipe_from_db(breakfast_session, "pancakes")

    # Assert
    # Omelette should still be saved
    all_recipes = breakfast_session.scalars(select(Recipe)).all()
    assert len(all_recipes) == 1
    assert all_recipes[0].name == "omelette"


# Removing a recipe keeps its ingredients but deletes its links to them
def test_remove_recipe_keeps_ingredients(eggs_session):
    # Arrange
    app.add_ingredient_to_db(eggs_session, "milk", "dairy and eggs")
    app.add_recipe_to_db(eggs_session, "pancakes", ["eggs", "milk"])

    # Act
    app.remove_recipe_from_db(eggs_session, "pancakes")

    # Assert
    # Both ingredients are still saved
    ingredients = eggs_session.scalars(select(Ingredient)).all()
    assert len(ingredients) == 2
    # No leftover rows in the recipe_ingredients table
    rows = eggs_session.scalars(select(RecipeIngredient)).all()
    assert len(rows) == 0


# Removing a recipe that doesn't exist raises an error
def test_remove_recipe_must_exist(test_session):
    # Arrange
    # Nothing added

    # Act + Assert
    with pytest.raises(app.RecipeNotFoundError):
        app.remove_recipe_from_db(test_session, "pancakes")


# The code tells the cook if the recipe they want to remove doesn't exist
def test_user_told_if_recipe_doesnt_exist(monkeypatch, capsys, omelette_session):
    # Arrange
    monkeypatch.setattr(app, "session", omelette_session)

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
def test_remove_recipe_empty_name(monkeypatch, capsys, omelette_session):
    # Arrange
    monkeypatch.setattr(app, "session", omelette_session)

    answers = [""]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.remove_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "Recipe name can't be empty." in output


# The user is told if there are no recipes to remove
def test_user_told_if_no_recipes_to_remove(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)

    # Act
    app.remove_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "You don't have any recipes yet." in output

# Tests for find recipes

# A recipe shows up when every ingredient is in stock
def test_recipe_found_when_all_in_stock(omelette_session):
    # Arrange
    # From the fixture: eggs and an omelette recipe are already saved

    # Act
    result = app.find_possible_recipes_from_db(omelette_session)

    # Assert
    assert len(result) == 1
    assert result[0].name == "omelette"


# A recipe doesn't show up if one of its ingredients is out of stock
def test_recipe_not_found_when_missing_ingredient(breakfast_session):
    # Arrange
    app.remove_ingredient_from_db(breakfast_session, "milk")

    # Act
    result = app.find_possible_recipes_from_db(breakfast_session)

    # Assert
    # Only the omelette can still be made
    names = []
    for recipe in result:
        names.append(recipe.name)
    assert names == ["omelette"]

# A recipe can be made again once the missing ingredient is restocked
def test_recipe_found_after_restock(omelette_session):
    # Arrange
    app.remove_ingredient_from_db(omelette_session, "eggs")

    # Act
    app.add_ingredient_to_db(omelette_session, "eggs", "dairy and eggs")

    # Assert
    result = app.find_possible_recipes_from_db(omelette_session)
    assert len(result) == 1


# The user sees the recipes they can make
def test_user_sees_recipes_they_can_make(monkeypatch, capsys, omelette_session):
    # Arrange
    monkeypatch.setattr(app, "session", omelette_session)

    # Act
    app.find_possible_recipes()

    # Assert
    output = capsys.readouterr().out
    assert "Recipes you can make:" in output
    assert "- omelette: eggs" in output


# The user is told if they can't make anything
def test_user_told_if_no_recipes_can_be_made(monkeypatch, capsys, omelette_session):
    # Arrange
    monkeypatch.setattr(app, "session", omelette_session)
    app.remove_ingredient_from_db(omelette_session, "eggs")

    # Act
    app.find_possible_recipes()

    # Assert
    output = capsys.readouterr().out
    assert "You can't make any recipes with your current ingredients." in output


# Tests for list recipes

# Every saved recipe is returned with newest first
def test_all_recipes_listed(breakfast_session):
    # Act
    result = app.list_recipes_from_db(breakfast_session)

    # Assert
    names = []
    for recipe in result:
        names.append(recipe.name)

    assert names == ["pancakes", "omelette"]

# The user is told if there are no recipes to search through
def test_user_told_if_no_recipes_to_find(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)

    # Act
    app.find_possible_recipes()

    # Assert
    output = capsys.readouterr().out
    assert "You don't have any recipes yet." in output


# Recipes still show up even if an ingredient is out of stock
def test_out_of_stock_recipes_still_listed(omelette_session):
    # Arrange
    app.remove_ingredient_from_db(omelette_session, "eggs")

    # Act
    result = app.list_recipes_from_db(omelette_session)

    # Assert
    assert len(result) == 1


# The user sees their recipes
def test_user_sees_recipes(monkeypatch, capsys, omelette_session):
    # Arrange
    monkeypatch.setattr(app, "session", omelette_session)

    # Act
    app.list_recipes()

    # Assert
    output = capsys.readouterr().out
    assert "Your recipes:" in output
    assert "- omelette: eggs" in output




# Tests for change recipe

# An ingredient can be added to a recipe
def test_ingredient_added_to_recipe(breakfast_session):
    # Arrange
    # From the fixture: eggs, milk, an omelette and pancakes are already saved
    recipe = app.find_recipe(breakfast_session, "omelette")

    # Act
    app.change_recipe_in_db(breakfast_session, recipe, "add", "milk")

    # Assert
    names = []
    for ingredient in recipe.ingredients:
        names.append(ingredient.name)
    assert sorted(names) == ["eggs", "milk"]


# An ingredient can be removed from a recipe but stays in the database
def test_ingredient_removed_from_recipe(breakfast_session):
    # Arrange
    # From the fixture: eggs, milk, an omelette and pancakes are already saved
    recipe = app.find_recipe(breakfast_session, "pancakes")

    # Act
    app.change_recipe_in_db(breakfast_session, recipe, "remove", "milk")

    # Assert
    names = []
    for ingredient in recipe.ingredients:
        names.append(ingredient.name)
    assert names == ["eggs"]
    # Milk is still saved as an ingredient
    assert app.find_ingredient(breakfast_session, "milk") is not None


# Changing a recipe is case-insensitive
def test_change_recipe_case_insensitive(breakfast_session):
    # Arrange
    recipe = app.find_recipe(breakfast_session, "omelette")

    # Act
    app.change_recipe_in_db(breakfast_session, recipe, "add", " MILK ")

    # Assert
    assert len(recipe.ingredients) == 2


# An added ingredient has to exist
def test_change_recipe_added_ingredient_must_exist(omelette_session):
    # Arrange
    recipe = app.find_recipe(omelette_session, "omelette")

    # Act + Assert
    with pytest.raises(app.IngredientNotFoundError):
        app.change_recipe_in_db(omelette_session, recipe, "add", "flour")


# An ingredient can't be added to a recipe twice
def test_change_recipe_no_duplicate_ingredient(omelette_session):
    # Arrange
    recipe = app.find_recipe(omelette_session, "omelette")

    # Act + Assert
    with pytest.raises(app.DuplicateIngredientError):
        app.change_recipe_in_db(omelette_session, recipe, "add", "eggs")


# A removed ingredient has to be in the recipe
def test_change_recipe_removed_ingredient_must_be_in_recipe(breakfast_session):
    # Arrange
    recipe = app.find_recipe(breakfast_session, "omelette")

    # Act + Assert
    with pytest.raises(app.IngredientNotFoundError):
        app.change_recipe_in_db(breakfast_session, recipe, "remove", "milk")


# The last ingredient in a recipe can't be removed
def test_change_recipe_cant_remove_last_ingredient(omelette_session):
    # Arrange
    recipe = app.find_recipe(omelette_session, "omelette")

    # Act + Assert
    with pytest.raises(app.EmptyRecipeError):
        app.change_recipe_in_db(omelette_session, recipe, "remove", "eggs")

    # The omelette still has its eggs
    recipe = app.find_recipe(omelette_session, "omelette")
    assert len(recipe.ingredients) == 1


# The user is walked through changing a recipe
def test_user_changes_recipe(monkeypatch, capsys, breakfast_session):
    # Arrange
    monkeypatch.setattr(app, "session", breakfast_session)

    # Types a wrong choice first, then add
    answers = ["omelette", "change", "add", "milk"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.change_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "Please type add or remove." in output
    assert "Changed omelette: eggs, milk" in output

# The user is told if there are no recipes to change
def test_user_told_if_no_recipes_to_change(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)

    # Act
    app.change_recipe()

    # Assert
    output = capsys.readouterr().out
    assert "You don't have any recipes yet." in output
