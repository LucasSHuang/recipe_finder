"""
Shared fixtures for all test files in this folder.
pytest finds this file automatically, so test files
never need to import from it.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import Base
import models  # so the database knows about all our tables
from app import create_types


@pytest.fixture
def test_session():
    # A brand-new, empty database that only exists in memory.
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)
    # Give the test database the premade ingredient types
    create_types(session)
    return session
