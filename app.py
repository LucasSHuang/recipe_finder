"""
Entry point for the Recipe Finder app.
Run with: python app.py
"""

from sqlalchemy import select

from database import init_db, session
from models import Ingredient, Recipe, Type

# The premade ingredient types the user picks from - for now, can add custom later
TYPE_NAMES = [
    "dairy and eggs",
    "vegetables",
    "fruits",
    "protein",
    "grains",
    "spices and seasonings",
    "other",
]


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

    # Show the types as a numbered list
    print("Pick a type:")
    for i in range(len(TYPE_NAMES)):
        print(f"{i + 1}. {TYPE_NAMES[i]}")

    # Keep asking until they enter a valid type number
    while True:
        choice = input("Type number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(TYPE_NAMES):
            break
        print(f"Please enter a number from 1 to {len(TYPE_NAMES)}.")

    # Turn their number into the type name
    type_name = TYPE_NAMES[int(choice) - 1]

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

def create_types(session):
    # Make sure every ingredient type exists in the database
    for type_name in TYPE_NAMES:
        # Check if any of the types are in the table
        stmt = select(Type).where(Type.name == type_name)
        existing = session.scalars(stmt).first()
        # If not then add type
        if existing is None:
            session.add(Type(name=type_name))
    session.commit()


def remove_ingredient():
    pass


def list_ingredients():
    pass


def add_recipe():
    pass


def remove_recipe():
    pass


def list_recipes():
    pass


def find_recipes():
    pass


def main():
    init_db()
    create_types(session)
    run_menu()


if __name__ == "__main__":
    main()
