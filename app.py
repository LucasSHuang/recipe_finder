"""
Entry point for the Recipe Finder app.
Run with: python app.py
"""

from sqlalchemy import select

from database import init_db, session
from models import Ingredient, Recipe, Type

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
            list_recipes()
        elif choice == "7":
            find_recipes()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 0 to 7.")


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

    # Try to add it, and tell the user what happened
    if add_ingredient_to_db(session, name, type_name):
        print(f"Added {name}!")
    else:
        print(f"{name} is already in your ingredients.")


def add_ingredient_to_db(session, name, type_name):
    # Clean up the name so "  Eggs " and "eggs" count as the same ingredient
    name = name.strip().lower()

    # Check if this ingredient is already in the database
    stmt = select(Ingredient).where(Ingredient.name == name)
    existing = session.scalars(stmt).first()
    if existing is not None:
        return False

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
    pass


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
        for name in ingredients_by_type[type_name]:
            print(f"- {name}")


def list_ingredients_by_type(session):
    # Dictionary of type name
    ingredients_by_type = {}

    # get every type
    stmt = select(Type).order_by(Type.id)
    types = session.scalars(stmt).all()

    for ingredient_type in types:
        #collect all the names of every ingredient with that type
        names = []
        for ingredient in ingredient_type.ingredients:
            names.append(ingredient.name)

        # Only keep types that have at least one ingredient
        if len(names) > 0:
            ingredients_by_type[ingredient_type.name] = names

    return ingredients_by_type


def add_recipe():
    pass


def remove_recipe():
    pass


def list_recipes():
    pass


def find_recipes():
    pass

# Initialize the database if there is none
def main():
    init_db()
    run_menu()


if __name__ == "__main__":
    main()
