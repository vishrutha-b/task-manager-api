"""
conftest.py — pytest shared fixtures

Now that CI uses a real MongoDB service container, we don't need to mock
the database. Tests connect to the real MongoDB just like locally with Compass.

The MONGODB_URL env var is set to mongodb://localhost:27017 in both:
  - Local dev:  your MongoDB Compass connection
  - CI:         the GitHub Actions mongo:7.0 service container
"""

import asyncio

import pytest

from app.database import close_db, connect_db


@pytest.fixture(scope="session")
def event_loop():
    """Create a session-scoped event loop for all async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def setup_db():
    """
    Connect to real MongoDB once for the entire test session.
    Works both locally (Compass) and in CI (service container).
    """
    await connect_db()
    yield
    await close_db()
