import app


# When the program is executed, a numbered list of options pops up, including exit
def test_menu_shows_options(monkeypatch, capsys):
    # Arrange
    # The user only types "0", so the menu shows once and then quits
    answers = ["0"]

    # fake version of input and ensures program ends
    def fake_input(prompt):
        return answers.pop(0)

    # Use fake_input instead of the real input() for this test
    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.run_menu()

    # Assert
    # Grab everything that was printed while the menu ran
    output = capsys.readouterr().out
    # Every numbered option should be shown, including Quit
    assert "1. Add ingredient" in output
    assert "2. Remove ingredient" in output
    assert "3. List ingredients (by type)" in output
    assert "4. Add recipe" in output
    assert "5. Remove recipe" in output
    assert "6. List recipes" in output
    assert "7. Find recipes I can make" in output
    assert "8. Update Ingredients (cooked a recipe)" in output
    assert "9. Change recipe" in output
    assert "10. Find missing ingredients" in output
    assert "0. Quit" in output


# If an invalid option is chosen, the user is prompted to choose another option.
def test_invalid_choice(monkeypatch, capsys):
    # Arrange
    # The user types something that isn't a menu option ("abc"),
    # then "0" to quit
    answers = ["abc", "0"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.run_menu()

    # Assert
    output = capsys.readouterr().out
    # The user should be told their choice was invalid
    assert "Invalid choice" in output
    # The menu should show again so they can pick another option:
    # once at the start, and once after the invalid choice
    assert output.count("Recipe Finder") == 2


# Choosing 0 exits the program.
def test_zero_exits(monkeypatch, capsys):
    # Arrange
    # The user types "0" right away
    answers = ["0"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    # If "0" did NOT exit, the menu would ask for another answer,
    # the answers list would be empty, and pop(0) would crash the test
    app.run_menu()

    # Assert
    output = capsys.readouterr().out
    # The goodbye message means the quit option ran
    assert "Goodbye!" in output


# Listing recipes with none saved tells the user and goes back to the menu
def test_list_recipes_with_none_keeps_menu_running(monkeypatch, capsys, test_session):
    # Arrange
    monkeypatch.setattr(app, "session", test_session)
    # The user picks list recipes, then "0" to quit
    answers = ["6", "0"]

    def fake_input(prompt):
        return answers.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    # Act
    app.run_menu()

    # Assert
    output = capsys.readouterr().out
    assert "You don't have any recipes yet." in output
    # The menu kept going until they chose to quit
    assert "Goodbye!" in output
