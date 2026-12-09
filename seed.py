"""
The starting data for recipes.db.
init_db() uses this to fill a brand-new database.
"""

from models import Ingredient, Recipe, Type

# The premade ingredient types the user picks from for now, can add custom later
TYPES = [
    Type(id=1, name="dairy and eggs"),
    Type(id=2, name="vegetables"),
    Type(id=3, name="fruits"),
    Type(id=4, name="protein"),
    Type(id=5, name="grains"),
    Type(id=6, name="spices and seasonings"),
    Type(id=7, name="other"),
]

def seed_db(session):
    # Add the types first so ingredients have a type to point at
    session.add_all(TYPES)
    session.commit()

    # Give each type a name so the ingredients below are easy to read
    dairy = TYPES[0]
    vegetables = TYPES[1]
    fruits = TYPES[2]
    protein = TYPES[3]
    grains = TYPES[4]
    spices = TYPES[5]
    other = TYPES[6]

    # Ingredients in the pantry
    milk = Ingredient(name="milk", type=dairy)
    eggs = Ingredient(name="eggs", type=dairy)
    butter = Ingredient(name="butter", type=dairy)
    cheese = Ingredient(name="cheese", type=dairy)
    tomato = Ingredient(name="tomato", type=vegetables)
    onion = Ingredient(name="onion", type=vegetables)
    garlic = Ingredient(name="garlic", type=vegetables)
    carrot = Ingredient(name="carrot", type=vegetables)
    banana = Ingredient(name="banana", type=fruits)
    lemon = Ingredient(name="lemon", type=fruits)
    apple = Ingredient(name="apple", type=fruits)
    chicken = Ingredient(name="chicken", type=protein)
    ground_beef = Ingredient(name="ground beef", type=protein)
    pasta = Ingredient(name="pasta", type=grains)
    rice = Ingredient(name="rice", type=grains)
    bread = Ingredient(name="bread", type=grains)
    flour = Ingredient(name="flour", type=grains)
    tortilla = Ingredient(name="tortilla", type=grains)
    salt = Ingredient(name="salt", type=spices)
    pepper = Ingredient(name="black pepper", type=spices)
    cinnamon = Ingredient(name="cinnamon", type=spices)
    olive_oil = Ingredient(name="olive oil", type=other)
    sugar = Ingredient(name="sugar", type=other)

    # Ingredients the cook ran out of
    lettuce = Ingredient(name="lettuce", type=vegetables, in_stock=False)
    bacon = Ingredient(name="bacon", type=protein, in_stock=False)

    # Recipes the cook can make
    scrambled_eggs = Recipe(name="scrambled eggs", ingredients=[eggs, butter, salt, pepper])
    spaghetti = Recipe(name="spaghetti", ingredients=[pasta, tomato, garlic, olive_oil, cheese])
    fried_rice = Recipe(name="chicken fried rice", ingredients=[rice, chicken, eggs, onion, carrot])
    grilled_cheese = Recipe(name="grilled cheese", ingredients=[bread, butter, cheese])
    pancakes = Recipe(name="banana pancakes", ingredients=[flour, milk, eggs, banana, sugar, cinnamon])

    # Recipes the cook can't make (missing lettuce or bacon)
    blt = Recipe(name="blt sandwich", ingredients=[bread, bacon, lettuce, tomato])
    tacos = Recipe(name="beef tacos", ingredients=[tortilla, ground_beef, onion, cheese, lettuce])

    # Save the recipes (their ingredients get saved along with them)
    session.add_all([scrambled_eggs, spaghetti, fried_rice, grilled_cheese, pancakes, blt, tacos])
    # Lemon and apple aren't in a recipe, so add them on their own
    session.add_all([lemon, apple])
    session.commit()
