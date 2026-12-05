"""
Entry point for the Recipe Finder app.
Run with: python app.py
"""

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
    pass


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
    run_menu()


if __name__ == "__main__":
    main()
