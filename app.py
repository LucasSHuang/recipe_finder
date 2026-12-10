"""
Entry point for the Recipe Finder app.
Run with: python app.py
"""

from sqlalchemy import select

from database import init_db, session
from models import Ingredient, Recipe, Type

# Custom errors
class IngredientNotFoundError(Exception):
    pass

class DuplicateIngredientError(Exception):
    pass

class DuplicateRecipeError(Exception):
    pass

class RecipeNotFoundError(Exception):
    pass

class IngredientOutOfStockError(Exception):
    pass

class NoRecipeError(Exception):
    pass

class EmptyRecipeError(Exception):
    pass


def print_menu():
    # Show the user every action they can take
    print("\nRecipe Finder")
    print("1. Add ingredient")
    print("2. Remove ingredient")
    print("3. List ingredients (by type)")
    print("4. Add recipe")
    print("5. Remove recipe")
    print("6. List recipes")
    print("7. Find recipes I can make")
    print("8. Update Ingredients (cooked a recipe)")
    print("9. Change recipe")
    print("10. Find missing ingredients")
    print("0. Quit")


def run_menu():
    # Keep showing the menu until the user chooses to quit
    while True:
        # List out options
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_ingredient()
        elif choice == "2":
            remove_ingredient()
        elif choice == "3":
            list_ingredients()
        elif choice == "4":
            add_recipe()
        elif choice == "5":
            remove_recipe()
        elif choice == "6":
            # Catch the error if there are no recipes
            try:
                list_recipes()
            except NoRecipeError as error:
                print(error)
        elif choice == "7":
            find_possible_recipes()
        elif choice == "8":
            update_ingredients()
        elif choice == "9":
            change_recipe()
        elif choice == "10":
            find_missing_ingredients()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 0 to 10.")


def add_ingredient():
    # Ask for the ingredient name
    name = input("Ingredient name: ").strip().lower()
    if name == "":
        print("Ingredient name can't be empty.")
        return

    # Get the types from the database
    stmt = select(Type).order_by(Type.id)
    types = session.scalars(stmt).all()

    # Show the types as a numbered list
    print("Pick a type:")
    for i in range(len(types)):
        print(f"{i + 1}. {types[i].name}")

    # Keep asking until they enter a valid type number
    while True:
        choice = input("Type number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(types):
            break
        print(f"Please enter a number from 1 to {len(types)}.")

    # Turn their number into the type name
    type_name = types[int(choice) - 1].name

    # Try to add it and show what happened
    try:
        add_ingredient_to_db(session, name, type_name)
        print(f"Added {name}!")
    except DuplicateIngredientError as error:
        print(error)


def add_ingredient_to_db(session, name, type_name):
    # Clean up the name so no duplicates
    name = name.strip().lower()

    # Check if this ingredient is already in the database
    stmt = select(Ingredient).where(Ingredient.name == name)
    result = session.scalars(stmt).first()
    if result is not None:
        # Already have it so it's a duplicate
        if result.in_stock:
            raise DuplicateIngredientError(f"{result} is already in your ingredients.")

        # Ran out of it before so just put it back in stock
        result.in_stock = True
        session.commit()
        return True

    # Find the type the user picked
    stmt = select(Type).where(Type.name == type_name)
    ingredient_type = session.scalars(stmt).first()

    # Save the new ingredient with its type
    session.add(Ingredient(name=name, type=ingredient_type))
    session.commit()
    return True


def create_type(session, name):
    # Clean up the name so no duplicates
    name = name.strip().lower()

    # Check if this type is already in the database
    stmt = select(Type).where(Type.name == name)
    existing = session.scalars(stmt).first()
    if existing is not None:
        return False

    # Save the new type
    session.add(Type(name=name))
    session.commit()
    return True


def remove_ingredient():
    # Stop if there's nothing to remove
    if len(list_ingredients_by_type(session)) == 0:
        print("You don't have any ingredients yet.")
        return

    # Show what they have so they know what to remove
    list_ingredients()

    # Ask which one to remove
    name = input("\nIngredient to remove: ")

    # Remove ingredient
    try:
        ingredient = remove_ingredient_from_db(session, name)
        print(f"Removed {ingredient}!")
    except (IngredientNotFoundError, IngredientOutOfStockError) as error:
        print(error)


def remove_ingredient_from_db(session, name):
    # Find the ingredient (only if it exists)
    ingredient = find_ingredient(session, name)

    # Can't remove something they already ran out of
    if not ingredient.in_stock:
        raise IngredientOutOfStockError(f"You're already out of {ingredient}.")

    # Mark it out of stock instead of deleting it so recipes keep their full ingredient list
    ingredient.in_stock = False
    session.commit()
    return ingredient

def find_ingredient(session, name):
    # Clean up the name so no duplicates
    name = name.strip().lower()

    # Look up the ingredient and error if it isn't there
    stmt = select(Ingredient).where(Ingredient.name == name)
    result = session.scalars(stmt).first()
    if result is None:
        raise IngredientNotFoundError(f"{name} doesn't exist in your ingredients.")
    return result

def list_ingredients():
    # Get ingredients grouped by type
    ingredients_by_type = list_ingredients_by_type(session)

    # Tell the user if nothing is saved yet
    if len(ingredients_by_type) == 0:
        print("You don't have any ingredients yet.")
        return

    # Print each type, then the ingredients under it
    for type_name in ingredients_by_type:
        print(f"\n{type_name}:")
        for ingredient in ingredients_by_type[type_name]:
            print(f"- {ingredient}")


def list_ingredients_by_type(session):
    # Dictionary of type name -> list of ingredients
    ingredients_by_type = {}

    # get every type
    stmt = select(Type).order_by(Type.id)
    types = session.scalars(stmt).all()

    for ingredient_type in types:
        # Collect all the in stock ingredients with that type
        ingredients = []
        for ingredient in ingredient_type.ingredients:
            if ingredient.in_stock:
                ingredients.append(ingredient)

        # Only keep types that have at least one ingredient
        if len(ingredients) > 0:
            ingredients_by_type[ingredient_type.name] = ingredients

    return ingredients_by_type


def update_ingredients():
    # Stop if there are no recipes to cook
    try:
        list_recipes()
    except NoRecipeError as error:
        print(error)
        return

    # Ask which recipe they made
    recipe_name = input("Which recipe did you make? ")

    # Try to use up its ingredients and show what happened
    try:
        recipe = update_ingredients_in_db(session, recipe_name)
        print(f"Made {recipe.name}! Its ingredients were used up. ")
    except (RecipeNotFoundError, IngredientOutOfStockError) as error:
        print(error)


def update_ingredients_in_db(session, recipe_name):
    # Find the recipe (errors if it doesn't exist)
    recipe = find_recipe(session, recipe_name)

    # Make sure they have every ingredient
    for ingredient in recipe.ingredients:
        if not ingredient.in_stock:
            raise IngredientOutOfStockError(f"You can't make {recipe.name}, you're out of {ingredient}.")

    # Use up every ingredient in the recipe
    for ingredient in recipe.ingredients:
        ingredient.in_stock = False
    session.commit()
    return recipe

def find_missing_ingredients():
    # Stop if there are no recipes to check
    try:
        list_recipes()
    except NoRecipeError as error:
        print(error)
        return
    # Ask which recipe they want to make
    recipe_name = input("Which recipe do you want to make? ")

    # Find what's missing and tell the user if the recipe doesn't exist
    try:
        missing = find_missing_ingredients_from_db(session, recipe_name)
    except RecipeNotFoundError as error:
        print(error)
        return
    # Tell them they have everything if nothing is missing
    name = recipe_name.strip().lower()
    if len(missing) == 0:
        print(f"You already have all the ingredients for {name}!")
        return

    # Print each ingredient they need to buy
    print(f"\nYou need to buy these for {name}:")
    for ingredient in missing:
        print(f"- {ingredient}")


def find_missing_ingredients_from_db(session, recipe_name):
    # Find the recipe
    recipe = find_recipe(session, recipe_name)

    # Collect every ingredient that's out of stock
    missing = []
    for ingredient in recipe.ingredients:
        if not ingredient.in_stock:
            missing.append(ingredient)
    return missing


def get_recipe_name():
     # Ask for the recipe name
        name = input("Recipe name: ").strip().lower()
        if name == "":
            print("Recipe name can't be empty.")
            return
        return name

def add_recipe():
    name = get_recipe_name()

    # Stop if the name was empty
    if name is None:
        return

    # Stop if this recipe already exists
    try:
        check_recipe_name(session, name)
    except DuplicateRecipeError as error:
        print(error)
        return

    # Keep asking for ingredients until they press Enter on an empty line
    print("Enter the ingredients one at a time. Press Enter on an empty line when done.")
    ingredient_names = []
    while True:
        ingredient_name = input("Ingredient: ").strip().lower()

        # Empty line means completed but check for at least one ingredient
        if ingredient_name == "":
            if len(ingredient_names) == 0:
                print("A recipe needs at least one ingredient.")
                continue
            break

        # Make sure it isn't already in this recipe or that it even exists
        try:
            check_recipe_ingredient(session, ingredient_name, ingredient_names)
        except (IngredientNotFoundError, DuplicateIngredientError) as error:
            print(f"{error} Try again.")
            continue

        ingredient_names.append(ingredient_name)

    # Try to add it and tell the user what happened
    try:
        recipe = add_recipe_to_db(session, name, ingredient_names)
        print(f"Added {recipe.name}")
    except DuplicateRecipeError as error:
        print(error)

def check_recipe_ingredient(session, name, current_ingredients):
    # Clean up the name so no duplicates
    name = name.strip().lower()

    # Don't let the same ingredient go in one recipe twice
    if name in current_ingredients:
        raise DuplicateIngredientError(f"{name} is already in this recipe.")

    # Find it in the database
    return find_ingredient(session, name)


def check_recipe_name(session, name):
    # Clean up the name so no duplicates
    name = name.strip().lower()

    # Error if a recipe with this name is already in the database
    stmt = select(Recipe).where(Recipe.name == name)
    existing = session.scalars(stmt).first()
    if existing is not None:
        raise DuplicateRecipeError(f"{name} is already in your recipes.")
    return name


def add_recipe_to_db(session, name, ingredient_names):
    # Make sure it's not a duplicate
    name = check_recipe_name(session, name)

    # Find each ingredient and error if one is missing or if one is listed twice
    ingredients = []
    current_ingredients = []
    for ingredient_name in ingredient_names:
        ingredients.append(check_recipe_ingredient(session, ingredient_name, current_ingredients))
        current_ingredients.append(ingredient_name.strip().lower())

    # Save the new recipe linked to its ingredients and hand it back
    recipe = Recipe(name=name, ingredients=ingredients)
    session.add(recipe)
    session.commit()
    return recipe


def remove_recipe():
    # Stop if there's nothing to remove
    try:
        list_recipes()
    except NoRecipeError as error:
        print(error)
        return

    # Ask for the recipe name
    name = get_recipe_name()

    # Stop if the name was empty
    if name is None:
        return

    # Try to remove it and tell the user what happened
    try:
        remove_recipe_from_db(session, name)
        print(f"Removed {name}!")
    except RecipeNotFoundError as error:
        print(error)


def find_recipe(session, name):
    # Clean up the name so it matches how it was saved
    name = name.strip().lower()

    # Look up the recipe and error if it isn't there
    stmt = select(Recipe).where(Recipe.name == name)
    result = session.scalars(stmt).first()
    if result is None:
        raise RecipeNotFoundError(f"{name} doesn't exist in your recipes.")
    return result


def remove_recipe_from_db(session, name):
    # Find the recipe 
    recipe = find_recipe(session, name)

    # Delete it the recipe and removes rows in recipe_ingredients but the ingredients stay in the database
    session.delete(recipe)
    session.commit()
    return True


def list_recipes():
    # Get every saved recipe
    recipes = list_recipes_from_db(session)

    # Print each recipe with its ingredients
    print("\nYour recipes:")
    for recipe in recipes:
        print(f"- {recipe}")


def list_recipes_from_db(session):
    # Get every recipe by most recent
    stmt = select(Recipe).order_by(Recipe.id.desc())
    recipes = session.scalars(stmt).all()

    # Error if there are no recipes saved
    if len(recipes) == 0:
        raise NoRecipeError("You don't have any recipes yet.")
    return recipes



def find_possible_recipes():
    # Get the recipes they have everything for (stop if there are no recipes at all)
    try:
        recipes = find_possible_recipes_from_db(session)
    except NoRecipeError as error:
        print(error)
        return

    # Tell the user if they can't make anything
    if len(recipes) == 0:
        print("You can't make any recipes with your current ingredients.")
        return

    # Print each recipe with its ingredients
    print("\nRecipes you can make:")
    for recipe in recipes:
        print(f"- {recipe}")


def find_possible_recipes_from_db(session):
    # Get every recipe, newest first
    recipes = list_recipes_from_db(session)

    # Keep only the recipes where every ingredient is in stock
    possible = []
    for recipe in recipes:
        is_valid = True
        for ingredient in recipe.ingredients:
            if not ingredient.in_stock:
                is_valid = False
                break
        if is_valid:
            possible.append(recipe)

    return possible

def change_recipe():
    # Show their recipes and stop if there aren't any
    try:
        list_recipes()
    except NoRecipeError as error:
        print(error)
        return

    # Ask which recipe to change
    name = get_recipe_name()

    # Stop if the name was empty
    if name is None:
        return

    # Find the recipe and stop if it doesn't exist
    try:
        recipe = find_recipe(session, name)
    except RecipeNotFoundError as error:
        print(error)
        return

    # Keep asking until they type add or remove
    while True:
        choice = input("Do you want to add or remove an ingredient? ").strip().lower()
        if choice == "add" or choice == "remove":
            break
        print("Please type add or remove.")

    # Ask which ingredient
    ingredient_name = input("Ingredient: ")

    # Try to change it and tell the user what happened
    try:
        recipe = change_recipe_in_db(session, recipe, choice, ingredient_name)
        print(f"Changed {recipe.name}")
    except (IngredientNotFoundError, DuplicateIngredientError, EmptyRecipeError) as error:
        print(error)


def change_recipe_in_db(session, recipe, choice, ingredient_name):
    # Clean up the name so it matches how it was saved
    ingredient_name = ingredient_name.strip().lower()

    # Get the names of the ingredients already in the recipe
    current_ingredients = []
    for ingredient in recipe.ingredients:
        current_ingredients.append(ingredient.name)

    if choice == "add":
        # Make sure it exists and isn't already in the recipe
        ingredient = check_recipe_ingredient(session, ingredient_name, current_ingredients)
        recipe.ingredients.append(ingredient)
    else:
        # Make sure it's actually in the recipe
        if ingredient_name not in current_ingredients:
            raise IngredientNotFoundError(f"{ingredient_name} isn't in {recipe.name}.")

        # A recipe needs at least one ingredient
        if len(current_ingredients) == 1:
            raise EmptyRecipeError(f"You can't remove the last ingredient from {recipe.name}.")

        # Take it out of the recipe but keep the ingredient in the database
        ingredient = find_ingredient(session, ingredient_name)
        recipe.ingredients.remove(ingredient)

    session.commit()
    return recipe


# Initialize the database if there is none
def main():
    init_db()
    run_menu()


if __name__ == "__main__":
    main()
