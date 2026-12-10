import pytest
from sqlalchemy import select

import app
from models import Ingredient

# Tests for add ingredients

# A user should be prompted with which ingredient they want to add
def test_user_prompted_for_ingredient(monkeypatch, capsys, test_session):
    # Arrange
    # Make add_ingredient() save to the test database instead of the real one
    monkeypatch.setattr(app, "session", test_session)

    # What the pretend user types: "milk", then type 1
    answers = ["milk", "1"]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.add_ingredient()

    # Assert
    # Grab everything add_ingredient() printed
    output = capsys.readouterr().out
    # The name they typed was used to add the ingredient
    assert "Added milk!" in output


# A user should have to select what type of ingredient they are adding
def test_ingredient_saved_with_type(test_session):
    # Arrange
    name = "carrot"
    type_name = "vegetables"

    # Act
    app.add_ingredient_to_db(test_session, name, type_name)

    # Assert
    # Look up the carrot and check it was saved under the right type
    stmt = select(Ingredient).where(Ingredient.name == "carrot")
    carrot = test_session.scalars(stmt).first()
    assert carrot.type.name == "vegetables"


# User-inputted ingredients are added to the database
def test_ingredient_added_to_database(test_session):
    # Arrange
    name = "milk"
    type_name = "dairy and eggs"

    # Act
    result = app.add_ingredient_to_db(test_session, name, type_name)

    # Assert
    assert result == True
    # Milk should now be found in the database
    stmt = select(Ingredient).where(Ingredient.name == "milk")
    milk = test_session.scalars(stmt).first()
    assert milk is not None


# The user's input is case-insensitive so that no duplicates are made
def test_case_insensitive_no_duplicates(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "Milk", "dairy and eggs")

    # Act + Assert
    # Same ingredient with different capitalization should raise error
    with pytest.raises(app.DuplicateIngredientError):
        app.add_ingredient_to_db(test_session, "MILK", "dairy and eggs")

    # Only one ingredient should be saved
    all_ingredients = test_session.scalars(select(Ingredient)).all()
    assert len(all_ingredients) == 1


# The code lets the cook know if an ingredient is already added
def test_user_told_if_already_added(monkeypatch, capsys, test_session):
    # Arrange
    # Make add_ingredient() save to the test database instead of the real one
    monkeypatch.setattr(app, "session", test_session)
    # Milk is already saved before the user tries to add it
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")

    # The pretend user tries to add milk again, picking type 1
    answers = ["milk", "1"]

    # Fake input(): hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.add_ingredient()

    # Assert
    # Grab everything add_ingredient() printed
    output = capsys.readouterr().out
    # The user should be told milk is already there
    assert "already in your ingredients" in output

# Tests for list ingredients

# The user sees a list of categories with their ingredients
def test_user_sees_ingredients_by_type(monkeypatch, capsys, test_session):
    # Arrange
    # Make list_ingredients() read from the test database
    monkeypatch.setattr(app, "session", test_session)
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")
    app.add_ingredient_to_db(test_session, "carrot", "vegetables")

    # Act
    app.list_ingredients()

    # Assert
    # Grab everything list_ingredients() printed
    output = capsys.readouterr().out
    assert "dairy and eggs:" in output
    assert "- milk" in output
    assert "vegetables:" in output
    assert "- carrot" in output


# Only ingredients stored in the database are included
def test_only_stored_ingredients_included(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")

    # Act
    result = app.list_ingredients_by_type(test_session)

    # Assert
    # Only dairy and eggs should show up, holding just milk
    assert len(result) == 1
    assert result["dairy and eggs"][0].name == "milk"


# Categories with no ingredients are not printed
def test_empty_categories_not_included(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")

    # Act
    result = app.list_ingredients_by_type(test_session)

    # Assert
    # Fruits has no ingredients, so it shouldn't be in the result
    assert "fruits" not in result


# The app tells the user if there are no ingredients stored at all
def test_user_told_if_no_ingredients(monkeypatch, capsys, test_session):
    # Arrange
    # Empty test database, with no ingredients added
    monkeypatch.setattr(app, "session", test_session)

    # Act
    app.list_ingredients()

    # Assert
    output = capsys.readouterr().out
    assert "You don't have any ingredients yet." in output


# Tests for remove ingredients

# The ingredient is marked out of stock
def test_ingredient_removed_from_database(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")

    # Act
    app.remove_ingredient_from_db(test_session, "milk")

    # Assert
    # Milk is still saved but out of stock
    stmt = select(Ingredient).where(Ingredient.name == "milk")
    milk = test_session.scalars(stmt).first()
    assert milk.in_stock is False


# Removing is case-insensitive
def test_remove_is_case_insensitive(test_session):
    # Arrange
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")

    # Act
    app.remove_ingredient_from_db(test_session, "MILK")

    # Assert
    # Milk should be out of stock
    stmt = select(Ingredient).where(Ingredient.name == "milk")
    milk = test_session.scalars(stmt).first()
    assert milk.in_stock is False


# Removing an ingredient that isn't saved raises an error
def test_remove_missing_ingredient_errors(test_session):
    # Act + Assert
    # Egg was never added, so removing it should raise an error
    with pytest.raises(app.IngredientNotFoundError):
        app.remove_ingredient_from_db(test_session, "egg")


# The user sees their ingredients, picks one, and is told it was removed
def test_user_told_ingredient_removed(monkeypatch, capsys, test_session):
    # Arrange
    # Make remove_ingredient() use the test database
    monkeypatch.setattr(app, "session", test_session)
    app.add_ingredient_to_db(test_session, "milk", "dairy and eggs")

    # The pretend user types "milk"
    answers = ["milk"]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.remove_ingredient()

    # Assert
    output = capsys.readouterr().out
    # The list was shown first, then the success message
    assert "- milk" in output
    assert "Removed milk!" in output


# The user is told if there's nothing to remove
def test_user_told_if_nothing_to_remove(monkeypatch, capsys, test_session):
    # Arrange
    # Empty test database, with no ingredients added
    monkeypatch.setattr(app, "session", test_session)

    # Act
    app.remove_ingredient()

    # Assert
    output = capsys.readouterr().out
    assert "You don't have any ingredients yet." in output

# Potentially need to add tests here for the new in_stock variable


# Tests for update ingredients

# Test database with pasta, tomato, cheese and a spaghetti recipe that uses them
@pytest.fixture
def spaghetti_session(test_session):
    app.add_ingredient_to_db(test_session, "pasta", "grains")
    app.add_ingredient_to_db(test_session, "tomato", "vegetables")
    app.add_ingredient_to_db(test_session, "cheese", "dairy and eggs")
    app.add_recipe_to_db(test_session, "spaghetti", ["pasta", "tomato", "cheese"])
    return test_session


# User prompted for which recipe they made
def test_user_prompted_for_recipe_made(monkeypatch, capsys, spaghetti_session):
    # Arrange
    # Make update_ingredients() use the test database
    monkeypatch.setattr(app, "session", spaghetti_session)

    # The pretend user says they made spaghetti
    answers = ["spaghetti"]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.update_ingredients()

    # Assert
    output = capsys.readouterr().out
    assert "Made spaghetti!" in output


# The user's input should be case-insensitive
def test_cooked_recipe_case_insensitive(spaghetti_session):
    # Act
    recipe = app.update_ingredients_in_db(spaghetti_session, "SPAGHETTI")

    # Assert
    assert recipe.name == "spaghetti"


# The app uses up the ingredients in that recipe
def test_recipe_ingredients_used_up(spaghetti_session):
    # Act
    recipe = app.update_ingredients_in_db(spaghetti_session, "spaghetti")

    # Assert
    # Every ingredient in the recipe should be out of stock
    for ingredient in recipe.ingredients:
        assert ingredient.in_stock == False


# The app tells the user if cooking that recipe is valid
def test_user_told_if_cant_make_recipe(monkeypatch, capsys, spaghetti_session):
    # Arrange
    monkeypatch.setattr(app, "session", spaghetti_session)
    # They ran out of cheese, so they can't make spaghetti
    app.remove_ingredient_from_db(spaghetti_session, "cheese")

    # The pretend user says they made spaghetti
    answers = ["spaghetti"]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.update_ingredients()

    # Assert
    output = capsys.readouterr().out
    assert "you're out of cheese" in output
    # Pasta should not have been used up since the recipe failed
    pasta = app.find_ingredient(spaghetti_session, "pasta")
    assert pasta.in_stock == True


# The app tells the user if that recipe exists
def test_user_told_if_recipe_doesnt_exist(monkeypatch, capsys, spaghetti_session):
    # Arrange
    monkeypatch.setattr(app, "session", spaghetti_session)

    # The pretend user says they made pizza, which isn't saved
    answers = ["pizza"]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.update_ingredients()

    # Assert
    output = capsys.readouterr().out
    assert "pizza doesn't exist in your recipes." in output


# Changes saved to database
def test_cooked_recipe_changes_saved(spaghetti_session):
    # Act
    app.update_ingredients_in_db(spaghetti_session, "spaghetti")

    # Assert
    # Ask the database directly: no ingredients should still be in stock
    stmt = select(Ingredient).where(Ingredient.in_stock == True)
    in_stock = spaghetti_session.scalars(stmt).all()
    assert len(in_stock) == 0


# The user is told if there are no recipes to cook
def test_user_told_if_no_recipes_to_cook(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)

    # Act
    app.update_ingredients()

    # Assert
    output = capsys.readouterr().out
    assert "You don't have any recipes yet." in output


# Tests for find missing ingredients

# The app tells the user what ingredients they need
def test_missing_ingredients_found(spaghetti_session):
    # Arrange
    app.remove_ingredient_from_db(spaghetti_session, "cheese")

    # Act
    missing = app.find_missing_ingredients_from_db(spaghetti_session, "spaghetti")

    # Assert
    # Only cheese should be missing
    names = []
    for ingredient in missing:
        names.append(ingredient.name)
    assert names == ["cheese"]


# Nothing is missing when every ingredient is in stock
def test_no_missing_ingredients(spaghetti_session):
    # Act
    missing = app.find_missing_ingredients_from_db(spaghetti_session, "spaghetti")

    # Assert
    assert len(missing) == 0


# The user's input should be case-insensitive
def test_missing_ingredients_case_insensitive(spaghetti_session):
    # Arrange
    app.remove_ingredient_from_db(spaghetti_session, "cheese")

    # Act
    missing = app.find_missing_ingredients_from_db(spaghetti_session, "SPAGHETTI")

    # Assert
    assert len(missing) == 1


# Checking a recipe that doesn't exist gives an error
def test_missing_ingredients_recipe_must_exist(spaghetti_session):
    # Act and Assert
    with pytest.raises(app.RecipeNotFoundError):
        app.find_missing_ingredients_from_db(spaghetti_session, "pizza")


# The user sees which ingredients they need to buy
def test_user_sees_missing_ingredients(monkeypatch, capsys, spaghetti_session):
    # Arrange
    monkeypatch.setattr(app, "session", spaghetti_session)
    app.remove_ingredient_from_db(spaghetti_session, "cheese")

    # The pretend user wants to make spaghetti
    answers = ["spaghetti"]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.find_missing_ingredients()

    # Assert
    output = capsys.readouterr().out
    assert "You need to buy these for spaghetti:" in output
    assert "- cheese" in output


# The user is told when they already have everything
def test_user_told_no_missing_ingredients(monkeypatch, capsys, spaghetti_session):
    # Arrange
    monkeypatch.setattr(app, "session", spaghetti_session)

    # The pretend user wants to make spaghetti
    answers = ["spaghetti"]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.find_missing_ingredients()

    # Assert
    output = capsys.readouterr().out
    assert "You already have all the ingredients for spaghetti!" in output


# The user is told if the recipe doesn't exist
def test_user_told_missing_recipe_doesnt_exist(monkeypatch, capsys, spaghetti_session):
    # Arrange
    monkeypatch.setattr(app, "session", spaghetti_session)

    # The pretend user wants to make pizza, which isn't saved
    answers = ["pizza"]

    # Hands back the next answer each time it's called
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() during this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.find_missing_ingredients()

    # Assert
    output = capsys.readouterr().out
    assert "pizza doesn't exist in your recipes." in output
