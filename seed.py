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
    # Add the starting rows. Types go in first, so every ingredient's type_id points at a type that already exists. Add the rest later
    session.add_all(TYPES)
    session.commit()
