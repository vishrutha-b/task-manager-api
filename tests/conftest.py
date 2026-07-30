"""
conftest.py — pytest shared fixtures

IMPORTANT: The FastAPI app uses a lifespan that connects to MongoDB on startup.
In CI there is no real MongoDB, so we mock the entire database layer here.
This file is automatically loaded by pytest before any test runs.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def mock_mongodb(monkeypatch):
    """
    Auto-applied to every test.
    Replaces connect_db and close_db with no-ops so the app lifespan
    does not try to reach a real MongoDB instance during tests.
    Also stubs get_tasks_collection() so router tests don't need a real DB.
    """
    # Mock the DB connection functions
    monkeypatch.setattr("app.database.connect_db", AsyncMock())
    monkeypatch.setattr("app.database.close_db", AsyncMock())

    # Stub the collection returned by get_tasks_collection
    mock_collection = MagicMock()
    mock_collection.create_index = AsyncMock()
    mock_collection.find_one = AsyncMock(return_value=None)
    mock_collection.insert_one = AsyncMock()
    mock_collection.find = MagicMock(return_value=MagicMock(
        skip=MagicMock(return_value=MagicMock(
            limit=MagicMock(return_value=MagicMock(
                sort=MagicMock(return_value=MagicMock(
                    to_list=AsyncMock(return_value=[])
                ))
            ))
        ))
    ))
    mock_collection.update_one = AsyncMock()
    mock_collection.delete_one = AsyncMock()

    monkeypatch.setattr("app.database.get_tasks_collection", lambda: mock_collection)

    yield mock_collection
