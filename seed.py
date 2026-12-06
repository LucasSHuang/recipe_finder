"""
Code to fill the database with sample data.
Run once on an empty database: python seed.py
"""

from database import init_db, session
from models import Ingredient, Recipe, Type

# Initialize our database
init_db()

# The premade ingredient types the user picks from - for now, can add custom later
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
    """Add the starting rows. Types go in first, so every ingredient's
    type_id points at a type that already exists."""
    session.add_all(TYPES)
    session.commit()
