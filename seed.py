"""
Code to fill the database with sample data.
Run once on an empty database: python seed.py
"""

from database import init_db, session
from models import Ingredient, Recipe

# Initialize our database
init_db()
