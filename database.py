"""
The file that holds the logic to
initialize and connect to the database.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

# All of this is essentially copying the database.py from the apartment/pet projects
DB_FILE = "recipes.db"

engine = create_engine(f"sqlite:///{DB_FILE}", echo=False)

# The session we use to talk to the database
session = Session(engine)


# Base is the class all of our models will extend
class Base(DeclarativeBase):
    pass


def init_db():
    """
    If recipes.db doesn't exist, create it: make the tables, then fill them.

    If the file is already there, do nothing. (create_all() never changes a
    table that already exists, so to rebuild the tables after changing
    models.py, delete recipes.db and run again.)
    """
    if os.path.exists(DB_FILE):
        return

    import models  # registers the model classes with Base
    from seed import seed_db

    Base.metadata.create_all(engine)
    seed_db(session)
