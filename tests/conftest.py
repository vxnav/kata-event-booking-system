# conftest.py = special file name
# pytest finds it by itself and loads it before running any test
# this file is never imported
# fixtures are put inside it
# fixtures: piece of setup that a test needs before it runs, and cleanup afterwards

import pytest
# TestClient is a fake visitor that sends requets to app w/o starting a real server
from fastapi.testclient import TestClient

# used to make practice db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

# practice db
# line below marks the function as a fixture
@pytest.fixture
# session_factory = name of the fixture
# tmp_path = fixture built into pytest - gives empty temp folder that pytest deletes later
# each test gets its own folder
def session_factory(tmp_path):
    """A fresh SQLite file per test, deleted automatically by pytest."""
    # db file = tests.db (diff from events.db created in database.py)
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield sessionmaker(bind=engine, autoflush=False)
    engine.dispose()


@pytest.fixture
def db(session_factory):
    """An open session on the practice database, closed after the test."""
    session = session_factory()
    yield session
    session.close()

# fixture and fake visitor
@pytest.fixture
def client(session_factory):
    # stand-in for real get_db
    # real get_db calls SessionLocal to get events.db
    # this one calls session_factory to get test.db
    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    # whenever an endpoint aksks for get_db, give it override_get_db instead
    # so duing tests, /health talks to the practice db
    app.dependency_overrides[get_db] = override_get_db

    # Not used as a context manager, so the app's lifespan (which would create
    # tables in the real events.db) does not run during tests.
    # Without 'with', startup is skipped (so lifespan in main.py doesn't run and end up creating events.db)
    yield TestClient(app)

    # after test is finishes, this removes the stand-in so app goes back to use real get_db
    app.dependency_overrides.clear()

'''
1. A test asks for client.
2. pytest sees that client needs session_factory → creates the practice database.
3. client swaps get_db for the stand-in and creates the fake visitor.
4. The test runs.
5. client removes the swap.
6. session_factory closes the practice database.
7. pytest deletes the temporary folder.
'''
