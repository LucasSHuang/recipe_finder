from sqlalchemy import select

import app
from models import Ingredient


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

    # Act
    # Same ingredient, different capitalization
    result = app.add_ingredient_to_db(test_session, "MILK", "dairy and eggs")

    # Assert
    assert result == False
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
